"""从正文主编辑源同步分解实验，保留实际代码与输出。"""
from pathlib import Path
import json
ch=Path(__file__).resolve().parent.parent
nb=json.loads((ch/'Notebook/第02章_关键词NPC.ipynb').read_text(encoding='utf-8'))
indices=[11,12,13,14,15,16,17,18,19,20,21]
nb['cells']=[nb['cells'][i] for i in indices]
(ch/'NPC实验/第02章_分解实验.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding='utf-8')
print('已从正文同步三个分解实验及当前输出。')
