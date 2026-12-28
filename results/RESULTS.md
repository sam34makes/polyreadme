# The 20 alerts of the final test

80 public projects that were not used while building the tool, 361 translations, 22 December 2026.
An independent AI judge (Claude) read both passages of each alert. **No human has checked the labels**,
and a contradiction does not say which side is right. Links point to the exact version that was read.

| Project | Language | Files | Translation says | English says | Judged |
|---|---|---|---|---|---|
| AlexsJones/llmfit | ja | 1 | [`llmfit recommend --json --limit 5`](https://github.com/AlexsJones/llmfit/blob/1a05b85f350eb9eadb96d60a0e68a447bc53503e/README.ja.md?plain=1#L470) | [`llmfit recommend`](https://github.com/AlexsJones/llmfit/blob/1a05b85f350eb9eadb96d60a0e68a447bc53503e/README.md?plain=1#L205) | wrong-match: Top-5 JSON example matched to plain recommend; English also has --json separately |
| AlexsJones/llmfit | ja | 1 | [`llmfit list`](https://github.com/AlexsJones/llmfit/blob/1a05b85f350eb9eadb96d60a0e68a447bc53503e/README.ja.md?plain=1#L461) | [`llmfit`](https://github.com/AlexsJones/llmfit/blob/1a05b85f350eb9eadb96d60a0e68a447bc53503e/README.md?plain=1#L189) | wrong-match: List-all-models subcommand compared with bare TUI launch command |
| ChatGPTNextWeb/NextChat | zh-CN | 1 | [`-e PROXY_URL=http://127.0.0.1:7890`](https://github.com/ChatGPTNextWeb/NextChat/blob/1d3dc331512929a4b1d3e82354e72acce33b5c7a/README_CN.md?plain=1#L345) | [`-e PROXY_URL=http://localhost:7890`](https://github.com/ChatGPTNextWeb/NextChat/blob/1d3dc331512929a4b1d3e82354e72acce33b5c7a/README.md?plain=1#L425) | harmless: localhost and 127.0.0.1 are the same loopback; English uses both |
| GhostTroops/scan4all | zh-CN | 1 | [`./scan4all -l nmapScanResults.xml  -v`](https://github.com/GhostTroops/scan4all/blob/f5707c9e2c2c7abbc3bba3e7d4f14c082e1bf3f9/README_CN.md?plain=1#L62) | [`./scan4all -l nmapRssuilt.xml -v`](https://github.com/GhostTroops/scan4all/blob/f5707c9e2c2c7abbc3bba3e7d4f14c082e1bf3f9/README.md?plain=1#L63) | harmless: Only an example filename differs; English has a typo |
| Kanaries/graphic-walker | zh-CN | 1 | [`yarn workspace @kanaries/graphic-walker build:app`](https://github.com/Kanaries/graphic-walker/blob/6eb8c789edcdcf53defb961f37a681c904a257b8/README.zh-CN.md?plain=1#L85) | [`yarn workspace @kanaries/graphic-walker build`](https://github.com/Kanaries/graphic-walker/blob/6eb8c789edcdcf53defb961f37a681c904a257b8/README.md?plain=1#L110) | real: Different build script: build:app versus build for the standalone app |
| Zfinix/eleven | ar | 18 | [`curl -fsSL https://raw.githubusercontent.com/Zfinix/eleven/main/install.sh \| sh`](https://github.com/Zfinix/eleven/blob/86779a6964e8c7f7ac350da19423987e2be341be/README_ar.md?plain=1#L45) | [`curl -fsSL https://eleven.chizi.app/install.sh \| bash`](https://github.com/Zfinix/eleven/blob/86779a6964e8c7f7ac350da19423987e2be341be/README.md?plain=1#L56) | real: Old raw GitHub installer piped to sh; English uses eleven.chizi.app and bash |
| jiwoochris/artex-global | zh-CN | 1 | [`git clone https://github.com/Autumn-27/ARTEX.git`](https://github.com/jiwoochris/artex-global/blob/06b36d7219244c5e2b6467394f60eca160c785cf/README.zh.md?plain=1#L77) | [`git clone https://github.com/jiwoochris/artex-global.git`](https://github.com/jiwoochris/artex-global/blob/06b36d7219244c5e2b6467394f60eca160c785cf/README.md?plain=1#L96) | real: Clones upstream repo, which English says is unreachable, instead of this fork |
| jwasham/coding-interview-university | zh-CN | 1 | [`git remote add upstream https://github.com/jwasham/coding-interview-university`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/translations/README-cn.md?plain=1#L200) | [`git remote add upstream https://github.com/jwasham/coding-interview-university.git`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/README.md?plain=1#L246) | harmless: Same GitHub remote URL, only the .git suffix is missing |
| jwasham/coding-interview-university | bg | 3 | [`git clone git@github.com:<your_github_username>/coding-interview-university.git`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/translations/README-bg.md?plain=1#L245) | [`git clone https://github.com/<YOUR_GITHUB_USERNAME>/coding-interview-university.git`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/README.md?plain=1#L244) | real: SSH clone URL instead of HTTPS; fails without a GitHub SSH key |
| jwasham/coding-interview-university | bg | 2 | [`git push --force`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/translations/README-bg.md?plain=1#L259) | [`git push`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/README.md?plain=1#L256) | real: Old rebase workflow force-pushes; English merges and uses plain push |
| jwasham/coding-interview-university | bg | 2 | [`git remote add jwasham https://github.com/jwasham/coding-interview-university`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/translations/README-bg.md?plain=1#L248) | [`git remote add upstream https://github.com/jwasham/coding-interview-university.git`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/README.md?plain=1#L246) | real: Remote named jwasham, not upstream; old workflow but internally consistent |
| jwasham/coding-interview-university | bg | 2 | [`git commit -m "Marked x"`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/translations/README-bg.md?plain=1#L256) | [`git commit -am "Marked personal progress"`](https://github.com/jwasham/coding-interview-university/blob/2399df2f688ba9fafe11c399cc067d7270921bb1/README.md?plain=1#L253) | harmless: Commit message text differs; preceding git add makes -a unnecessary |
| nirholas/cryptocurrency.cv | ar | 6 | [`curl "https://cryptocurrency.cv/api/digest"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/locales/README.ar.md?plain=1#L243) | [`curl "https://cryptocurrency.cv/api/ai/summarize"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/README.md?plain=1#L179) | real: AI summary endpoint is /api/digest; English gives /api/ai/summarize, never mentions digest |
| nirholas/cryptocurrency.cv | bg | 24 | [`curl "https://cryptocurrency.cv/api/news?limit=10"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/locales/README.bg.md?plain=1#L57) | [`curl https://cryptocurrency.cv/api/news`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/README.md?plain=1#L62) | harmless: Same endpoint with optional limit parameter that English still documents |
| nirholas/cryptocurrency.cv | ar | 6 | [`curl "https://cryptocurrency.cv/api/search?q=ethereum"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/locales/README.ar.md?plain=1#L240) | [`curl "https://cryptocurrency.cv/api/archive?q=bitcoin%20etf"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/README.md?plain=1#L198) | wrong-match: News search compared with historical archive search; English still documents /api/search |
| nirholas/cryptocurrency.cv | bg | 14 | [`curl "https://cryptocurrency.cv/api/search?q=ethereum%20upgrade"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/locales/README.bg.md?plain=1#L63) | [`curl "https://cryptocurrency.cv/api/search?q=bitcoin%20etf"`](https://github.com/nirholas/cryptocurrency.cv/blob/28ffafc4a57c310265bf72cb3770a102e74d554b/README.md?plain=1#L68) | harmless: Same search endpoint, only the example query differs |
| rust-embedded/rust-raspberrypi-OS-tutorials | es | 1 | [`bundle install --path .vendor/bundle --without development`](https://github.com/rust-embedded/rust-raspberrypi-OS-tutorials/blob/644474cc09f755249f9c55d99a5d1e07a2562fc7/README.ES.md?plain=1#L92) | [`bundle config set --local without 'development'`](https://github.com/rust-embedded/rust-raspberrypi-OS-tutorials/blob/644474cc09f755249f9c55d99a5d1e07a2562fc7/README.md?plain=1#L92) | real: Deprecated bundle install flags; English uses bundle config set --local |
| stablyai/orca | uk | 1 | [`APK 0.0.78`](https://github.com/stablyai/orca/blob/2ffbd2d70ec53679eb9ec584d5d44a53610a9483/docs/readme/README.uk.md?plain=1#L96) | [`APK 0.0.81`](https://github.com/stablyai/orca/blob/2ffbd2d70ec53679eb9ec584d5d44a53610a9483/README.md?plain=1#L96) | real: Outdated Android APK version and download URL: 0.0.78 versus 0.0.81 |
| stepfun-ai/Step-3.5-Flash | zh-CN | 1 | [`docker pull lmsysorg/sglang:latest`](https://github.com/stepfun-ai/Step-3.5-Flash/blob/21d85a5f6c291f3f138da0bc09979af43345251a/README.zh-CN.md?plain=1#L261) | [`docker pull lmsysorg/sglang:dev-pr-18084`](https://github.com/stepfun-ai/Step-3.5-Flash/blob/21d85a5f6c291f3f138da0bc09979af43345251a/README.md?plain=1#L265) | real: Different Docker tag: latest versus dev-pr-18084 |
| svc-develop-team/so-vits-svc | zh-CN | 1 | [`python preprocess_hubert_f0.py --f0_predictor dio --use_diff --num_processes 8`](https://github.com/svc-develop-team/so-vits-svc/blob/730930d337d171479eadf305f96cbed4bb393e77/README_zh_CN.md?plain=1#L342) | [`python preprocess_hubert_f0.py --f0_predictor dio --num_processes 8`](https://github.com/svc-develop-team/so-vits-svc/blob/730930d337d171479eadf305f96cbed4bb393e77/README.md?plain=1#L339) | real: Adds --use_diff for optional shallow diffusion, which needs an extra NSF-HiFiGAN download |

"Files" counts the translations of that project with the same alert.

## Planted errors

One error at a time was put into translations of the same 80 projects, at most three per project.

| Planted error | Caught |
|---|---|
| command: older version | 19/20 |
| command: other flag | 69/77 |
| command: other package | 96/97 |
| command: last word lost | 106/117 |
| version in the text | 53/55 |
| whole section removed (as a note) | 139/151 |

## How the tool got here

The first version was tested on 80 other projects. Only 24 of 63 alerts were real, so the matching was
rebuilt to compare lines that stand in the same place. A second test on 80 new projects gave 10 real of 29,
the rest harmless localisation such as `--lang zh` turned into `--lang ja`, which is now allowed. The table above is the third
test, on 80 projects unseen until then. Version 0.1.0 is the tool that was tested. Repositories were chosen by
hand-written searches, so they are not a random sample of GitHub.

## After version 0.1.0

The reader was later fixed to stop skipping some commands (see the [changelog](../CHANGELOG.md)). The numbers
above were not measured again, because the texts of the 80 projects are not in this repository. On the 14
translations linked in the first table, the fixed version raises the same alerts as 0.1.0.
