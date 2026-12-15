## Contributing


[List of contributors](https://github.com/yeasy/hyperledger_code_fabric/graphs/contributors).

The source for this book is open source and hosted on GitHub. Contributions are welcome at [github.com/yeasy/hyperledger\_code\_fabric](https://github.com/yeasy/hyperledger_code_fabric).

First, `fork` the repository to your GitHub account, for example, `docker_user/hyperledger_code_fabric`. Then `clone` it locally and configure your user information.

```sh
$ git clone git@github.com:docker_user/hyperledger_code_fabric.git
$ cd hyperledger_code_fabric
$ git config user.name "yourname"
$ git config user.email "your email"
```

Commit your changes and push them to your repository.

```sh
$ #do some change on the content
$ git commit -am "Fix issue #1: change helo to hello"
$ git push
```

Finally, submit a pull request on GitHub.

We also recommend periodically syncing your repository with the upstream project.

```sh
$ git remote add upstream https://github.com/yeasy/hyperledger_code_fabric
$ git fetch upstream
$ git checkout master
$ git rebase upstream/master
$ git push -f origin master
```
