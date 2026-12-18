# 读取与维护

[回到首页](README.md) · [当前进度](CURRENT.md)

## 首次放入 GitHub

新建专用私有仓库。解压后将内层项目目录里的内容放在仓库根目录，确认首页直接显示学习目录，不要只传 ZIP。若已初始化 README，将本项目首页内容合并进去。无需开启 Pages。没有任何密钥需要上传。

## 给新对话的开场指令

> 请读取我指定的 GitHub 私有仓库最新提交，先读 AGENTS.md 和 progress.json，再读 current 对应的讲义和 discussion。请告诉我读到的提交版本与上次停下的位置。从第一项未答题继续，如果我已发答案就先讨论回答。只使用本分支资料，不要把历史评语当作我的话。

把仓库链接放在上面这段话之前。新对话需要有该私有仓库的读取权限。网页直接点首页的“从上次停下的位置继续”。

## 命令行

在项目根目录使用 Python 3.9+。Windows 可将 python 换成 py。读取远端还需要本机已登录并有权限的 GitHub CLI。将 OWNER/REPO 改为实际仓库名。

```bash
python study.py read
python study.py read --repo OWNER/REPO
python study.py read --repo OWNER/REPO --ref main
```

第一条读取本地文件。第二条请求默认分支的最新提交。第三条显式指定分支。远程模式打印提交 SHA，进度、讲义和问题都从这个 SHA 获取。命令只读，失败时不会用离线版本冒充最新记录。课程分支不同于聊天分支，不会自行交换内容。

## 每次课程结束

1. 在当前讨论页追加新回答与独立评语，在观点日志补写有证据的变化。
2. 修改 progress.json。部分作答只从 pending 删去已答项，next_action 指向剩余问题。新课另建讲义与讨论页，更新 lessons、current、discussion、首页和日期。没有约定下一课编号时保留为建议。
3. 运行以下两条命令，再把本次变动一起提交并推送。

```bash
python study.py build
python study.py check
```

4. 用远程读取命令确认输出 SHA 和待答项。离线包包含建档时的快照。脚本不会后台监听聊天或自动推送。只有已提交并推送的内容能从 GitHub 读取。
