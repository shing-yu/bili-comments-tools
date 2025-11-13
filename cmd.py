from snownlp import SnowNLP
from snownlp import sentiment

sentiment.load('sentiment.marshal')

def analyze_sentiment(text):
    """
    分析给定文本的情感倾向。

    Args:
        text (str): 需要分析的文本内容。

    Returns:
        dict: 包含情感得分和情感类别的字典。
              'score' 键对应情感得分（0到1之间），
              'sentiment' 键对应情感类别（'positive', 'negative', 'neutral'）。
    """
    s = SnowNLP(text)
    score = s.sentiments  # 获取情感得分

    # 根据得分划分情感类别
    if score > 0.6:
        sentiment_label = '积极'
    elif score < 0.4:
        sentiment_label = '消极'
    else:
        sentiment_label = '中性'
    return {
        'score': score,
        'sentiment': sentiment_label
    }

while True:
    user_input = input("文本> ")
    if user_input.lower() == 'exit':
        break
    result = analyze_sentiment(user_input)
    print(f"情感得分: {result['score']:.4f}, 情感类别: {result['sentiment']}")