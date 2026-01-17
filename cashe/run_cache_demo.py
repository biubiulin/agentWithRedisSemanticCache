# run_cache_demo.py
from cashe.wrapper import SemanticCacheWrapper
from cashe.config import config

# 1) 启动缓存（会主动 ping Redis）
cache = SemanticCacheWrapper.from_config(config)
# # 2.1) 预置问答对写入redis
# pairs = [
#     ("How do I get a refund?", "Visit your orders page and select Request Refund."),
#     ("How do I reset my password?", "Use Forgot Password on login page."),
# ]
# cache.hydrate_from_pairs(pairs, clear=True)

# 2.2) 从CSV灌入测试集写入redis（可选）
import pandas as pd
df = pd.read_csv("../data/test_dataset.csv")
# 本CSV列名为 question/answer（已对齐 wrapper 默认参数）
cache.hydrate_from_df(df, q_col="question", a_col="answer", clear=True)
#
# 3) 查询（语义相似检索）
result = cache.check("How can i getting my money back?", num_results=1)
print(result)  # CacheResults(query=..., matches=[CacheResult(...)])

# # 查看所有的cache(distance_threshold=1)
# result = cache.check("checking cache", distance_threshold=1.0, num_results=100)
# print(result)

