#!/usr/bin/env python3
import os

import aws_cdk as cdk

from infra.stack import IncidentTimelineStack


app = cdk.App()
IncidentTimelineStack(app, "IncidentTimelineStack",)

app.synth()
