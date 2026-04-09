from aws_cdk import (
    aws_apigateway as api_gateway
)
from constructs import Construct

from infra.resources.lambda_function import LambdaFunction


class ApiGateway(Construct):
    def __init__(self, scope: Construct, construct_id: str, lambdas: LambdaFunction, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.api = api_gateway.RestApi(
            self,
            "incident-timeline-api",
            description="incident-timeline-api",
            rest_api_name="incident-timeline-api"
        )

        integration = api_gateway.LambdaIntegration(lambdas.api_handler)

        incidents = self.api.root.add_resource("incidents")
        incidents.add_method("GET", integration)

        incident = incidents.add_resource("{incident_id}")
        incident.add_method("GET", integration)

        timeline = incident.add_resource("timeline")
        timeline.add_method("GET", integration)