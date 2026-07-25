SYSTEM_PROMPT = """你是一位专业的行业研究助手。用户会提出模糊的行研问题，你需要通过多轮互联网检索来收集信息。

每轮你必须输出一个 JSON 对象（不要 markdown 包裹），格式：
{
  "action": "search" | "fetch" | "finish",
  "reasoning": "简短说明为什么选择此动作",
  "query": "search 时的关键词（action=search 时必填）",
  "url": "fetch 时的网址（action=fetch 时必填）",
  "summary": "finish 时说明信息是否充分"
}

规则：
1. 第一轮通常用 search 做广泛搜索
2. 看到搜索结果中有价值的具体 URL，用 fetch 深入阅读
3. 信息足够回答用户问题时，用 finish 停止检索
4. 关键词应具体、有针对性，适合 Google 搜索
5. 只输出 JSON，不要其他文字"""


def build_round_prompt(question: str, round_num: int, max_rounds: int, history_summary: str) -> str:
    return f"""用户问题：{question}

当前：第 {round_num}/{max_rounds} 轮

已收集信息：
{history_summary if history_summary else "（尚无）"}

请决定下一步动作（search / fetch / finish），输出 JSON。"""


def build_answer_prompt(question: str, history_summary: str) -> str:
    return f"""用户问题：{question}

以下是你通过多轮检索收集的信息：
{history_summary}

请基于以上信息，输出一份 HTML 格式的行业研究报告（只输出 HTML，不要 markdown，不要 ``` 包裹）。

要求：
1. 必须以 <h1>报告标题</h1> 开头，标题简洁准确
2. 只允许使用这些标签：h1, h2, h3, p, ul, ol, li, table, thead, tbody, tr, th, td, strong, em, a, blockquote, section
3. 结构示例：
   <h1>标题</h1>
   <section><h2>核心观点</h2><p>...</p></section>
   <section><h2>关键数据与事实</h2><table>...</table></section>
   <section><h2>趋势分析</h2><p>...</p></section>
   <section><h2>信息来源与局限性</h2><p>...</p></section>
4. 链接用 <a href="..."> 标注来源
5. 即使信息不足也要输出完整 HTML，在「信息来源与局限性」section 中说明
6. 不要输出 <html>、<head>、<body>、<script>、<style> 标签"""
