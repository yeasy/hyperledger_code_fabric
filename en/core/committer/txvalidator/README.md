### txvalidator

> Source version: Fabric 1.4 and earlier

This package validates the transactions in a block before the block is committed.

The `Validate()` method of TxValidator validates transactions concurrently. It checks the format and signature of each transaction, checks for duplicate transaction IDs, and calls a validation plugin to check the endorsement policy. The number of transactions validated at the same time is limited by `peer.validatorPoolSize`, which defaults to the number of CPUs.

The results are written to the TRANSACTIONS\_FILTER field of the block metadata. Invalid transactions stay in the block but do not update the state database.
