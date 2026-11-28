resource "aws_sqs_queue" "shipment_created" {
  name                      = "shipment-created"
  message_retention_seconds = 345600   # 4 days
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.shipment_created_dlq.arn
    maxReceiveCount     = 5
  })
}

resource "aws_sqs_queue" "shipment_created_dlq" {
  name                      = "shipment-created-dlq"
  message_retention_seconds = 1209600  # 14 days
}
