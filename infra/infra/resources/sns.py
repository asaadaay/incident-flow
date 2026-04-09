from aws_cdk import (
    aws_sns as sns,
    aws_sns_subscriptions  as subscriptions
)
from constructs import Construct


class SNS(Construct):
    def __init__(self, scope: Construct, construct_id: str, trigger_queue, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.cw_trigger_topic = sns.Topic(
            self,
            "cw-trigger-topic",
            display_name="cw-trigger-topic",
            topic_name="cw-trigger-topic"
        )

        self.cw_trigger_topic.add_subscription(
            subscriptions.SqsSubscription(trigger_queue)
        )