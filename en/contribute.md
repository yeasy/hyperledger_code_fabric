## Contributing

The source of this book is hosted on GitHub. Contributions are welcome at [github.com/yeasy/hyperledger\_code\_fabric](https://github.com/yeasy/hyperledger_code_fabric). See the [list of contributors](https://github.com/yeasy/hyperledger_code_fabric/graphs/contributors).

First, `fork` the repository to your GitHub account. Then `clone` it locally and configure your user information.

```sh
$ git clone git@github.com:your_account/hyperledger_code_fabric.git
$ cd hyperledger_code_fabric
$ git config user.name "yourname"
$ git config user.email "your email"
```

Each chapter states its source version below the title. When you rewrite a chapter for a newer release, name the exact version, for example `> Source version: Fabric v3.1.5`, and check that the files and functions it cites exist. `--fabric` points to a local Fabric repository that contains the tag for that version.

```sh
$ python3 tests/check_fabric_refs.py --fabric ../fabric
```

Commit your changes and push them to your repository.

```sh
$ #do some change on the content
$ git commit -am "Fix issue #1: change helo to hello"
$ git push
```

Finally, submit a pull request on GitHub. Contributions are published under the same license as the book, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Sync your repository with the upstream project from time to time.

```sh
$ git remote add upstream https://github.com/yeasy/hyperledger_code_fabric
$ git fetch upstream
$ git checkout master
$ git rebase upstream/master
$ git push -f origin master
```
