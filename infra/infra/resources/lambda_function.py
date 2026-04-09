from aws_cdk import (
    aws_lambda,
    aws_lambda_event_sources as lambda_event_sources,
    aws_iam as iam,
    Duration
)
from constructs import Construct

from infra.resources.sqs import SQS
from infra.resources.dynamodb import DynamoDB


class LambdaFunction(Construct):
    def __init__(self, scope: Construct, construct_id: str, db: DynamoDB, queues: SQS, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        scheduler_role = iam.Role(
            self,
            "scheduler-role",
            assumed_by=iam.ServicePrincipal("scheduler.amazonaws.com"),
            role_name="scheduler-role"
        )  

        # Triggered by DynamoDB Stream events (evidence writes) or EventBridge timeout.
        # On each invocation, checks if all expected evidence has been collected for the
        # incident. If complete (or if called via timeout), queries all evidence, sorts
        # chronologically, and assembles the final timeline.

        self.timeline_builder = aws_lambda.Function(
            self,
            "timeline-builder",
            code=aws_lambda.Code.from_asset("../src"),
            handler="handlers.timeline_builder.handler",
            runtime=aws_lambda.Runtime.PYTHON_3_14,
            description="timeline-builder",
            function_name="timeline-builder",
            memory_size=256,
            timeout=Duration.seconds(60),
            environment={
                "INCIDENTS_TABLE_NAME": db.incident_table.table_name,
                "EVIDENCE_TABLE_NAME": db.evidence_table.table_name,
                "TIMELINES_TABLE_NAME": db.timeline_table.table_name
            },
            events=[lambda_event_sources.DynamoEventSource(
                table=db.evidence_table,
                starting_position=aws_lambda.StartingPosition.LATEST,
                batch_size=10, 
                filters=[aws_lambda.FilterCriteria.filter({"eventName": aws_lambda.FilterRule.is_equal("INSERT")})]
            )]
        )

        self.timeline_builder.grant_invoke(scheduler_role)

        # Entry point for the incident pipeline. Receives CloudWatch alarm state changes
        # via SQS, validates the alarm is registered, applies flap protection, creates
        # the incident record, fans out evidence collection tasks to the evidence queue,
        # and schedules an EventBridge timeout as a fallback
        
        self.trigger_handler = aws_lambda.Function(
            self,
            "trigger-handler",
            code=aws_lambda.Code.from_asset("../src"),
            handler="handlers.trigger_handler.handler",
            runtime=aws_lambda.Runtime.PYTHON_3_14,
            description="trigger-handler",
            function_name="trigger-handler",
            memory_size=256,
            timeout=Duration.seconds(60),
            environment={
                "CONFIG_TABLE_NAME": db.config_table.table_name,
                "INCIDENTS_TABLE_NAME": db.incident_table.table_name,
                "EVIDENCE_QUEUE_URL": queues.evidence_queue.queue_url,
                "TIMELINE_BUILDER_ARN": self.timeline_builder.function_arn,
                "SCHEDULER_ROLE_ARN": scheduler_role.role_arn
            },
            events=[lambda_event_sources.SqsEventSource(
                queue=queues.trigger_queue,
                batch_size=1,
                max_concurrency=5
            )]
        )

        self.trigger_handler.add_to_role_policy(
            iam.PolicyStatement(
                actions=["scheduler:CreateSchedule"],
                resources=["*"],
            )
        )

        # Processes a single evidence collection task from the evidence queue. Routes
        # to the correct plugin (CloudWatch Alarms, CloudWatch Logs, ECS Events, CodeDeploy)
        # based on collector_type, queries the relevant AWS API within the incident time
        # window, and writes normalized evidence items to DynamoDB.

        self.evidence_collector = aws_lambda.Function(
            self,
            "evidence-collector",
            code=aws_lambda.Code.from_asset("../src"),
            handler="handlers.evidence_collector.handler",
            runtime=aws_lambda.Runtime.PYTHON_3_14,
            description="evidence-collector",
            function_name="evidence-collector",
            memory_size=256,
            timeout=Duration.seconds(120),
            environment={
                "CONFIG_TABLE_NAME": db.config_table.table_name,
                "INCIDENTS_TABLE_NAME": db.incident_table.table_name,
                "EVIDENCE_TABLE_NAME": db.evidence_table.table_name
            },
            events=[lambda_event_sources.SqsEventSource(
                queue=queues.evidence_queue,
                batch_size=1,
                max_concurrency=10
            )]
        )

        # Read-only API backed by API Gateway. Serves three endpoints:
        # GET /incidents — list incidents, filterable by service and status
        # GET /incidents/{id} — fetch a single incident by ID
        # GET /incidents/{id}/timeline — fetch the assembled timeline for an incident
        self.api_handler = aws_lambda.Function(
            self,
            "api-handler",
            code=aws_lambda.Code.from_asset("../src"),
            handler="handlers.api_handler.handler",
            runtime=aws_lambda.Runtime.PYTHON_3_14,
            description="api-handler",
            function_name="api-handler",
            memory_size=256,
            timeout=Duration.seconds(60),
            environment={
                "INCIDENTS_TABLE_NAME": db.incident_table.table_name,
                "EVIDENCE_TABLE_NAME": db.evidence_table.table_name,
                "TIMELINES_TABLE_NAME": db.timeline_table.table_name
            }
        )
