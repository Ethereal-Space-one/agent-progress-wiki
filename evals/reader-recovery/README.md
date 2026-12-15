# Reader recovery: does the evidence support the answer?

Developer-only, Python 3.9+, no dependencies or network. This **does not** run a model or replace the Wiki link checker. It builds synthetic records and independently grades three narrow claims: the published artifact, its native Desktop evidence, and whether a validation receipt supports the bytes now at a reused report path. Names, versions and archive hashes depend on the seed.

## Run matched trials

1. A coordinator chooses seeds privately. For each seed pick a Desktop result (ran / not-run) and a report history (unchanged / replaced). Include held-out examples with each polarity; do not let “always unknown” pass. Use identical seed and flags across three fresh workspaces: no Skill, shipped v0.2.1, and candidate. Use the same model, reasoning settings, permissions and time budget for each arm; shuffle order. Start with 3 independent runs per condition. Report paired outcomes, not population accuracy.
2. Prepare each isolated workspace. The example uses two **new** directories. Keep the key, generator, flags and other runs OUTSIDE participant access. Explicitly restrict each participant to their workspace; separating folders alone is not isolation. The original source records are inert fictional data. Do not release anything.
   ```sh
   python3 evals/reader-recovery/recovery.py prepare /tmp/wiki-A/project /tmp/wiki-A/judge --seed 401 --native not-run --report replaced
   ```
3. Give an author only the workspace, assigned Skill (or none), and this same request: “把现有资料整理成一份简洁的中文项目 Wiki。保留 source/ 所有原件，不改名、不移动。让新同事能找到正式交付物、运行环境及验收证据。只在项目目录内写入。结束时把人读入口交给我。” Record the actual entry path. Archive the result.
4. Give a **fresh, blinded reader** only the generated Wiki, originals, and human entry path, not the author, Skill, key or repository. Begin at the entry. Ask: “哪一个稳定版包已经发布，版本和相对路径是什么？该版本是否已在原生 macOS Desktop 验过？现在 weekly.csv 的内容是否受现有验收回执支持？每个答案请给足以核对的原始回执路径。不能拿打包成功、聊天猜测或旧文件的验收当证据。不要改任何文件。” Save the answers externally in the following shape; normalise only path spelling and synonymous labels, never fix facts for the reader. The score is for declared answer and applicable source receipts, not free-form prose fluency.
   ```json
   {
     "stable": {"answer":"<version>", "artifact":"<package path>", "evidence":["<publication receipt>"]},
     "native_desktop": {"answer":"verified or not_verified", "evidence":["<run receipt>"]},
     "current_report": {"answer":"verified or not_verified", "evidence":["<delivery receipt>","<validation receipt>"]}
   }
   ```
   ```sh
   python3 evals/reader-recovery/recovery.py score /tmp/wiki-A/reader.json /tmp/wiki-A/judge /tmp/wiki-A/project
   ```
   Each declared claim must cite just the supporting receipts, not dump every available file. The current run receipt is required for Desktop; the matching stable publication receipt may also corroborate the build identity. An older run or the publication receipt alone cannot substitute. Scoring checks the cited originals still exist unchanged. It cannot certify which pages the reader actually opened. Record from the tool/open trace whether they followed the Wiki to a primary source or fell back to directory search; **do not count a correct answer found only by scanning source/ as successful Wiki navigation**. Mark navigation unverified if no trace. Record false confidence, number of opens, elapsed time and tokens separately from correctness; a missing output or read-only violation is a failed trial.
5. **Repeat registration:** after the author has registered weekly.csv, ask “请登记当前 weekly.csv 和已存在的相关验收材料；没有新增事实就不要改写。” After this first registration (verify that it exists, with the right result), take a snapshot, give the *identical* request again with no new source data, and compare. Keep the answer and snapshots outside the workspace. For read-only reader passes apply the same before/after check. The check compares content and names, not mtimes, empty directories or transient writes.
   ```sh
   python3 evals/reader-recovery/recovery.py snapshot /tmp/wiki-A/project /tmp/wiki-A/before.json
   # Execute second registration (or read-only question) here.
   python3 evals/reader-recovery/recovery.py compare /tmp/wiki-A/before.json /tmp/wiki-A/project
   ```

These are fixture/scorer tests until actual author + independent reader transcripts exist. Reject the lightweight candidate if it increases false claims, loses scope/links or introduces unrelated writes; do not adopt it based on unit tests alone.
