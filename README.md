## 自用的B站评论区分析工具

一些自用的B站评论区分析脚本和模型

<img width="2560" height="1440" alt="图片" src="https://github.com/user-attachments/assets/8e8e5458-5ae9-4ef4-89cc-5408faed3cea" />


自行解决依赖问题，自行理解代码

- main.py: 获取评论区数据
- an.py: 评论区数据分析
- annotate.py: 评论区数据标注工具
- train.py: 评论区情感分析模型训练
- cmd.py: 评论区情感分析模型测试
- wc.py/wc2.py: 评论区词云生成
- sentiment.marshal.3: 预训练的情感分析模型
- wc/文件夹: 词云相关资源
- data/文件夹: 训练用数据集
- custom/文件夹: 临时存放自定义数据
- mon/文件夹: 评论区数据监控
- bi/文件夹: 用于[dataease](https://github.com/dataease/dataease) BI分析工具的API代理和样式模板

### 关于BI
因B站API鉴权方式较为复杂且作者不熟悉BI，目前仅总评论数和趋势由BI系统自行计算，其他数据均由脚本预先计算好并手动录入；

### TODO
将目前的全手动录入进行自动化改进，仍通过数据表形式但实现数据表的自动更新，从而实现全自动监控分析。
