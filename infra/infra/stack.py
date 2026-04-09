from aws_cdk import (
    Stack,
)
from constructs import Construct
from infra.resources.sns import SNS
from infra.resources.sqs import SQS
from infra.resources.dynamodb import DynamoDB
from infra.resources.lambda_function import LambdaFunction
from infra.resources.api_gateway import ApiGateway

class IncidentTimelineStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        
        db = DynamoDB(self, "DynamoDB")
        queues = SQS(self, "SQS")
        topics = SNS(self, "SNS", trigger_queue=queues.trigger_queue) 
        lambdas = LambdaFunction(self, "LambdaFunction", db=db, queues=queues)


        # Trigger handler
        db.config_table.grant_read_data(lambdas.trigger_handler)
        db.incident_table.grant_read_write_data(lambdas.trigger_handler)
        queues.evidence_queue.grant_send_messages(lambdas.trigger_handler)

        # Evidence collector
        db.config_table.grant_read_data(lambdas.evidence_collector)
        db.incident_table.grant_read_write_data(lambdas.evidence_collector)
        db.evidence_table.grant_write_data(lambdas.evidence_collector)

        # Timeline builder
        db.evidence_table.grant_read_data(lambdas.timeline_builder)
        db.incident_table.grant_read_write_data(lambdas.timeline_builder)
        db.timeline_table.grant_write_data(lambdas.timeline_builder)

        # API handler
        db.incident_table.grant_read_data(lambdas.api_handler)
        db.evidence_table.grant_read_data(lambdas.api_handler)
        db.timeline_table.grant_read_data(lambdas.api_handler)

        api = ApiGateway(self, "API", lambdas=lambdas)
