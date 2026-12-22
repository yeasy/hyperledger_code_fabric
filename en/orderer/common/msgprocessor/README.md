### msgprocessor Package

> Source version: Fabric 1.4 and earlier

Classifies and validates messages received through the Broadcast interface before they are ordered. If the channel configuration changes while a message is being ordered, the consensus module calls this package again to revalidate the message.
