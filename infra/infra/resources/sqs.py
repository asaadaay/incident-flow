from aws_cdk import (
    aws_sqs as sqs,
    Duration
)
from constructs import Construct


class SQS(Construct):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        trigger_dlq = sqs.Queue(
            self,
            "trigger-dlq",
            queue_name=f"trigger-dlq",
            retention_period=Duration.days(14),
        )
        self.trigger_queue = sqs.Queue(
            self,
            "trigger-queue",
            dead_letter_queue=sqs.DeadLetterQueue(
                max_receive_count=3,
                queue=trigger_dlq
            ),
            queue_name="trigger-queue",
            visibility_timeout=Duration.seconds(60)
        )

        evidence_dlq = sqs.Queue(
            self,
            "evidence-dlq",
            queue_name=f"evidence-dlq",
            retention_period=Duration.days(14),
        )
        self.evidence_queue = sqs.Queue(
            self,
            "evidence-queue",
            dead_letter_queue=sqs.DeadLetterQueue(
                max_receive_count=3,
                queue=evidence_dlq
            ),
            queue_name="evidence-queue",
            visibility_timeout=Duration.seconds(120)
        )