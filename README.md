# 中学AI通识课程 · 小智NPC

这门课以溪桥镇村民小智贯穿八个项目，面向初中生，通过问路、任务与闲聊观察不同方法怎样处理一句话。

教材用于奇点课堂。连接好了Notebook，单击代码单元，按 **Shift+Enter** 运行。配套HTML作品由课堂直接展示，学生不需要准备本地环境或启动服务。

## 编写依据

[完整课程大纲](%E8%AF%BE%E7%A8%8B%E5%A4%A7%E7%BA%B2.md)保留八章逐节设计、依赖与当前进度；[统一编写约定](%E7%BC%96%E5%86%99%E7%BA%A6%E5%AE%9A.md)维护最新要求；[组织思路（讨论稿）](%E7%BB%84%E7%BB%87%E6%80%9D%E8%B7%AF%EF%BC%88%E8%AE%A8%E8%AE%BA%E7%A8%BF%EF%BC%89.md)保留最初结构来源，已标明历史身份。编写时以用户最新明确要求和统一约定为准。

各章内部按正文、NPC实验、图片、教学文档与维护分类；`人工智能简史-01`、`-02`、`-03` 是从主稿生成的三文件交付目录。

## 当前教材

[第1章 台词NPC](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter01/Notebook/%E7%AC%AC01%E7%AB%A0_%E5%8F%B0%E8%AF%8DNPC.ipynb) · [完整HTML作品](https://chengqian212.github.io/ai-npc-textbook/chapter01/NPC%E5%AE%9E%E9%AA%8C/%E5%B0%8F%E6%99%BA_%E8%A7%84%E5%88%99%E7%89%88.html) · [教师参考](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter01/%E6%95%99%E5%AD%A6%E6%96%87%E6%A1%A3/%E6%95%99%E5%B8%88%E5%8F%82%E8%80%83.md)

第一章的四个代码格展示关键词判断、规则顺序、模板片段和默认回应。所有代码均可独立运行，学生不需要填写或修改程序。

[chapter01目录](https://github.com/chengqian212/ai-npc-textbook/tree/main/chapter01)包含本章Notebook、HTML、图片、教学方案和参考材料；各章共用[小镇设定](%E5%85%AC%E5%85%B1%E7%B4%A0%E6%9D%90/%E5%B0%8F%E9%95%87%E8%AE%BE%E5%AE%9A.json)。Notebook中的图片和作品入口统一使用本仓库链接。

[第2章 关键词NPC](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter02/Notebook/%E7%AC%AC02%E7%AB%A0_%E5%85%B3%E9%94%AE%E8%AF%8DNPC.ipynb) · [双版本HTML作品](https://chengqian212.github.io/ai-npc-textbook/chapter02/NPC%E5%AE%9E%E9%AA%8C/%E5%B0%8F%E6%99%BA_%E5%85%B3%E9%94%AE%E8%AF%8D%E7%89%88.html) · [教师参考](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter02/%E6%95%99%E5%AD%A6%E6%96%87%E6%A1%A3/%E6%95%99%E5%B8%88%E5%8F%82%E8%80%83.md)

第二章承接第一章的多关键词问题，支持导入第一章作品并切换比较。正文提供代码结果阅读引导、阈值取舍实验及两张并列历史照片。

[第3章 会学习的NPC](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter03/Notebook/%E7%AC%AC03%E7%AB%A0_%E4%BC%9A%E5%AD%A6%E4%B9%A0%E7%9A%84NPC.ipynb) · [双版本HTML作品](https://chengqian212.github.io/ai-npc-textbook/chapter03/NPC%E5%AE%9E%E9%AA%8C/%E5%B0%8F%E6%99%BA_%E6%83%85%E7%BB%AA%E7%89%88.html) · [教师参考](https://github.com/chengqian212/ai-npc-textbook/blob/main/chapter03/%E6%95%99%E5%AD%A6%E6%96%87%E6%A1%A3/%E6%95%99%E5%B8%88%E5%8F%82%E8%80%83.md)

第三章从标注例子中训练情绪分类网络，配有逐项图示、三个实验与读数说明。作品默认上一章关键词版，可切第三章同题比较，并补样本、训练和保存模型。

## 后续项目

1. 台词NPC，关键词与模板（已制作）
2. 关键词NPC，词语权重（教材与作品）
3. 会学习的NPC，情绪分类（教材与作品）
4. 懂近义词的NPC，向量匹配（选做，大纲）
5. 会听会说的NPC，语音输入输出（选做，大纲）
6. 大模型NPC，人设与知识依据（大纲）
7. 会办事的NPC，工具与状态（选做，大纲）
8. NPC擂台，同题比较（大纲）

后续章节完成后继续放入本仓库，当前不把大纲当作已完成教材。
