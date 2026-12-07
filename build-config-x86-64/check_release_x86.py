"""根据上次成功发布判定是否编译，失败后下次定时运行会重试。

与 AX6000 版 check_release.py 的区别：
- 源码不是 fork 里同步的 mt798x 25.12 分支，而是官方 immortalwrt/immortalwrt
  的 v25.12.2 标签（已核实：标签存在，指向提交 4fc16f2985a358bd43bb522e43f05395fcbd6ed5）。
  这里在运行时用 gh api 解析标签拿到提交号，标签本身不可变，解析结果是确定的。
- 配置哈希只算 5 个构建文件 + workflow 文件本身，不含 README.md，
  改文档不会触发重复编译。
- tag 前缀为 x86-64-25.12-。
"""
import json
import hashlib
import os
import subprocess
from pathlib import Path

SOURCE_REPO = 'immortalwrt/immortalwrt'
SOURCE_TAG = 'v25.12.2'
CONFIG_FILES = [
    'build-config-x86-64/x86-64.config',
    'build-config-x86-64/prepare_config_x86.py',
    'build-config-x86-64/check_release_x86.py',
    'build-config-x86-64/collect_release_x86.py',
    'build-config-x86-64/publish_release_x86.py',
]
WORKFLOW_FILE = '.github/workflows/x86-64-25.12.yml'


def api(path):
    result = subprocess.run(['gh', 'api', path], capture_output=True, text=True)
    if result.returncode:
        if '(HTTP 404)' in result.stderr:
            return None
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def resolve_source_sha():
    ref = api(f'repos/{SOURCE_REPO}/git/ref/tags/{SOURCE_TAG}')
    assert ref, f'官方源码标签不存在：{SOURCE_TAG}'
    obj = ref['object']
    if obj['type'] == 'tag':
        # 附注标签：再解一层拿到它指向的提交。
        tag_obj = api(f"repos/{SOURCE_REPO}/git/tags/{obj['sha']}")
        assert tag_obj and tag_obj['object']['type'] == 'commit', '标签未指向提交'
        return tag_obj['object']['sha']
    assert obj['type'] == 'commit', f"标签指向了意外的对象类型：{obj['type']}"
    return obj['sha']


if __name__ == '__main__':
    repo = os.environ['GITHUB_REPOSITORY']
    sha = resolve_source_sha()
    # 只算构建文件，不含 README.md，改文档不触发重复编译。
    objects = subprocess.check_output(['git', 'rev-parse'] +
                                      [f'HEAD:{p}' for p in CONFIG_FILES + [WORKFLOW_FILE]])
    config_sha = hashlib.sha256(objects).hexdigest()
    tag = f'x86-64-25.12-{sha[:12]}-{config_sha[:12]}'
    release = api(f'repos/{repo}/releases/tags/{tag}')
    build = os.environ.get('FORCE_BUILD') == 'true' or not release or release['draft']
    with Path(os.environ['GITHUB_OUTPUT']).open('a') as output:
        output.write(f'sha={sha}\ntag={tag}\nbuild={str(build).lower()}\n')
    with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as summary:
        summary.write(f'官方源码：`{SOURCE_REPO}` 标签 `{SOURCE_TAG}` 提交 `{sha}`\n\n发布标识：`{tag}`\n\n需要编译：{build}\n')
