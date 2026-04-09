from aws_cdk import (
    aws_dynamodb as dynamodb,
    RemovalPolicy
)
from constructs import Construct


class DynamoDB(Construct):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Stores static configuration: which alarms are registered as primary triggers
        # and which evidence sources to collect per service. Read by the Trigger Handler
        # and Evidence Collector Lambdas. Rarely written to — only when adding/updating
        # alarm registrations or evidence source settings.  
    
        self.config_table = dynamodb.Table(
            self,
            "config-table",
            table_name="config-table",
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            deletion_protection=False,
            removal_policy=RemovalPolicy.DESTROY,
            partition_key=dynamodb.Attribute(name="pk", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="sk", type=dynamodb.AttributeType.STRING),
        )

        # Stores the final assembled timeline for each incident. Written by the
        # Timeline Builder Lambda once all evidence is collected (or on timeout).
        # Read by the API Handler to serve GET /incidents/{id}/timeline requests.

        self.timeline_table = dynamodb.Table(
            self,
            "timeline-table",
            table_name="timeline-table",
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            deletion_protection=False,
            removal_policy=RemovalPolicy.DESTROY,
            partition_key=dynamodb.Attribute(name="pk", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="sk", type=dynamodb.AttributeType.STRING), 
        )

        # Stores incident records created when a registered alarm fires. Tracks the
        # full incident lifecycle (OPEN → COLLECTING → TIMELINE_BUILT → RESOLVED → CLOSED),
        # the time window used for evidence collection, and progress counters
        # (expected vs collected evidence count). GSI1 enables querying incidents by
        # service sorted by time — used for flap protection and the list API endpoint.
        
        self.incident_table = dynamodb.Table(
            self,
            "incident-table",
            table_name="incident-table",
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            deletion_protection=False,
            removal_policy=RemovalPolicy.DESTROY,
            partition_key=dynamodb.Attribute(name="pk", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="sk", type=dynamodb.AttributeType.STRING), 
        )

        # GSI to query incidents by service + time. Used by:
        # - Trigger Handler: flap protection (is there already an open incident for this service?)
        # - API Handler: list incidents filtered by service, sorted chronologically  

        self.incident_table.add_global_secondary_index(
            index_name="gsi1",
            partition_key=dynamodb.Attribute(name="gsi1pk", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="gsi1sk", type=dynamodb.AttributeType.STRING),
            projection_type=dynamodb.ProjectionType.ALL,  
        )

        # Stores normalized evidence items written by the Evidence Collector Lambda.
        # Each item represents a single finding (alarm state change, log insight,
        # ECS event, deployment). Stream enabled so the Timeline Builder Lambda is
        # triggered on every new evidence write — it checks if all expected evidence
        # has been collected and builds the timeline when ready.   
           
        self.evidence_table = dynamodb.Table(
            self,
            "evidence-table",
            table_name="evidence-table",
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            deletion_protection=False,
            removal_policy=RemovalPolicy.DESTROY,
            stream=dynamodb.StreamViewType.NEW_IMAGE,
            partition_key=dynamodb.Attribute(name="pk", type=dynamodb.AttributeType.STRING),
            sort_key=dynamodb.Attribute(name="sk", type=dynamodb.AttributeType.STRING), 
        )


