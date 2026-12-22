### upgrade.go

> Source version: Fabric 1.4 and earlier

Handles the `peer chaincode upgrade` command, which upgrades a chaincode instantiated on a channel to a new version. The new version must first be installed on the peer.

For example,

```bash
peer chaincode upgrade -C mychannel -n test_cc -o orderer0:7050 -c '{"Args":["init","a","100","b","200"]}' -v 1.1
```

The handler, `chaincodeUpgrade()`, calls `InitCmdFactory()` for initialization, then calls `upgrade()`, and finally sends the signed transaction it returns to the orderer. The process is the same as in [instantiate.go](instantiate_go.md), except that the first argument passed to lscc is upgrade.

Without `-P`, the new version uses the default endorsement policy. It does not keep the policy of the old version.
