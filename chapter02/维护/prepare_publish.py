"""兼容旧入口；统一从教材主稿准备发布或核对同步，不创建镜像和章节包。"""
from pathlib import Path
import subprocess
import sys

tool = Path(__file__).resolve().parents[2] / 'tools/publish.py'
sys.exit(subprocess.call([sys.executable, str(tool), 'prepare', *sys.argv[1:]]))
