# Git 刻意练习 — 行研智能体项目

> 配合项目开发进度，每完成一个模块后做对应章节练习。

---

## 第1课：初始化仓库

**目标：** 创建 Git 仓库，配置忽略规则，完成首次 push 到 GitHub。

**背景：** 版本控制从 `git init` 开始。`.env` 含密钥绝不能入库，用 `.env.example` 作模板。

**步骤：**

1. 确认已有首次 commit（设计 spec 已提交）
2. 创建 `.gitignore` 和 `.env.example`（Task 1 已完成）
3. 复制环境变量：`cp .env.example .env`，填入真实 Key
4. 确认 `.env` 未被跟踪：`git status`（不应出现 `.env`）
5. 在 GitHub 创建空仓库（不要勾选 README）
6. 关联远程并推送：
   ```bash
   git remote add origin git@github.com:YOUR_USER/research-agent.git
   git push -u origin master
   ```

**验证：** GitHub 页面能看到 `docs/superpowers/specs/` 目录。

**常见错误：**
- 把 `.env` 提交上去 → `git rm --cached .env` 后重新 commit
- `push` 被拒 → 检查 SSH key 或改用 HTTPS URL

---

## 第2课：有意义的 commit

**目标：** 练习原子 commit 和规范 commit message。

**背景：** 每个 commit 只做一件事，message 用 `feat:` / `fix:` / `docs:` / `chore:` 前缀。

**步骤：**

1. 完成 Task 3（Serper）后：`git log --oneline -3`
2. 查看某 commit 详情：`git show HEAD`
3. 若两个不相关改动在同一 commit，用 `git reset --soft HEAD~1` 撤销后拆分（Task 13 第5课会练）

**验证：** `git log --oneline` 每条 message 能独立描述一个变更。

**常见错误：**
- message 太模糊如 "update" → 改为 `feat(tools): add Serper search with error handling`

---

## 第3课：分支开发

**目标：** 用 feature 分支开发 agent 模块，再合并回 master。

**背景：** 分支让主分支保持稳定，功能在隔离环境开发。

**步骤：**

1. 创建分支：`git checkout -b feature/agent-loop`
2. 在分支上完成 Task 6、7（prompts + loop）
3. 查看分支：`git branch`
4. 切回 master 合并：`git checkout master && git merge feature/agent-loop`
5. 删除已合并分支：`git branch -d feature/agent-loop`

**验证：** `git log --oneline --graph` 显示 merge 节点。

**常见错误：**
- 在 master 上直接开发 → 习惯先 `git checkout -b feature/xxx`

---

## 第4课：制造并解决 merge 冲突

**目标：** 亲身体验冲突的产生与手动解决。

**背景：** 两人改同一文件同一区域时 Git 无法自动合并。

**步骤：**

1. 在 master 上修改 `backend/agent/prompts.py` 第1行 SYSTEM_PROMPT 末尾加 `# v1`
2. commit：`git commit -am "docs: mark prompts v1 on master"`
3. 创建分支：`git checkout -b feature/improve-prompts`
4. 在同一文件 SYSTEM_PROMPT 末尾加 `# improved`（与 v1 不同内容）
5. commit：`git commit -am "feat: improve system prompt"`
6. 切回 master 合并：`git checkout master && git merge feature/improve-prompts`
7. 看到 CONFLICT 后打开文件，保留两行合并结果，删除 `<<<<<<<` / `=======` / `>>>>>>>` 标记
8. 标记已解决：`git add backend/agent/prompts.py && git commit -m "merge: resolve prompts conflict"`

**验证：** `git log --oneline --graph` 无未解决冲突，文件内容正确。

**常见错误：**
- 忘记删除冲突标记 → 运行后端会语法错误或 prompt 含乱码
- 用 `git merge --abort` 可放弃本次 merge 重来

---

## 第5课：撤销与恢复

**目标：** 掌握 `restore`、`checkout`、`reset --soft`。

**步骤：**

1. 故意改坏 `README.md` 一行
2. 未 stage 时恢复：`git restore README.md`
3. 改坏并 `git add README.md`
4. 取消 stage：`git restore --staged README.md`
5. 做一个 commit 后后悔：`git reset --soft HEAD~1`（改动保留在暂存区）

**验证：** 每步后 `git status` 符合预期。

**常见错误：**
- `git reset --hard` 会丢失未 commit 改动，练习时慎用

---

## 第6课：GitHub Pull Request

**目标：** 走完整 PR 流程合并前端功能。

**步骤：**

1. `git checkout -b feature/frontend`
2. 完成 Task 10–12 前端开发
3. push 分支：`git push -u origin feature/frontend`
4. GitHub 上点 "Compare & pull request"
5. 填写 PR 标题和描述，创建 PR
6. 审查 diff，点击 Merge pull request
7. 本地同步：`git checkout master && git pull origin master`

**验证：** GitHub 显示 PR 已 merged，本地 master 含前端代码。

**常见错误：**
- PR 有冲突 → 本地 merge master 到 feature 分支，解决后 push

---

## 第7课：查看历史与 diff

**目标：** 熟练使用 log、diff、blame。

**步骤：**

1. 图形历史：`git log --oneline --graph --all`
2. 对比最近 3 个 commit：`git diff HEAD~3 HEAD`
3. 查看某文件谁改的：`git blame backend/agent/loop.py`
4. 查看某 commit 改了什么：`git show ad7e717`（替换为实际 hash）

**验证：** 能回答「loop.py 是谁在哪次 commit 引入的」。

---

## 第8课：Tag 与 Release

**目标：** 为第一个可用版本打 tag 并发布 Release。

**步骤：**

1. 确认测试通过、前后端联调 OK
2. 打 tag：`git tag -a v0.1.0 -m "First working research agent"`
3. 推送 tag：`git push origin v0.1.0`
4. GitHub → Releases → Draft a new release → 选 v0.1.0 tag
5. 填写 Release notes（功能列表、启动方式）

**验证：** GitHub Releases 页面有 v0.1.0。

**常见错误：**
- 忘记 push tag → 远程看不到，`git push origin v0.1.0` 单独推
