"""
LangGraph-based AI News Processing System
"""
import os
from typing import TypedDict, List, Dict, Any
from datetime import datetime
import feedparser
import httpx
from bs4 import BeautifulSoup

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

load_dotenv()

os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
os.environ["LANGSMITH_TRACING"] = os.getenv("LANGSMITH_TRACING", "true")
os.environ["LANGSMITH_PROJECT"] = os.getenv("LANGSMITH_PROJECT", "learn_langsmith_multi_agent_devin")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class NewsState(TypedDict):
    """State for the news processing graph"""
    raw_articles: List[Dict[str, Any]]
    processed_articles: List[Dict[str, Any]]
    summaries: List[str]
    error: str


NEWS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.artificialintelligence-news.com/feed/",
    "https://news.ycombinator.com/rss",
]


def fetch_news_node(state: NewsState) -> NewsState:
    """Fetch news from various AI-related RSS feeds"""
    print("📰 Fetching news from RSS feeds...")
    raw_articles = []
    
    for feed_url in NEWS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:5]:  # Get top 5 from each feed
                article = {
                    "title": entry.get("title", "No title"),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "summary": entry.get("summary", "")[:500],  # Limit summary length
                    "source": feed.feed.get("title", "Unknown"),
                }
                raw_articles.append(article)
        except Exception as e:
            print(f"Error fetching from {feed_url}: {e}")
            continue
    
    state["raw_articles"] = raw_articles
    print(f"✅ Fetched {len(raw_articles)} articles")
    return state


def process_with_ai_node(state: NewsState) -> NewsState:
    """Process articles with AI to generate insights and summaries"""
    print("🤖 Processing articles with AI...")
    
    if not DEEPSEEK_API_KEY:
        state["error"] = "DEEPSEEK_API_KEY not configured"
        return state
    
    try:
        llm = ChatOpenAI(
            model="deepseek-chat",
            openai_api_key=DEEPSEEK_API_KEY,
            openai_api_base=DEEPSEEK_BASE_URL,
            temperature=0.7,
        )
        
        processed_articles = []
        summaries = []
        
        for article in state["raw_articles"][:10]:  # Process top 10 articles
            try:
                messages = [
                    SystemMessage(content="You are an AI news analyst. Provide concise, insightful summaries of AI-related news articles."),
                    HumanMessage(content=f"""
Analyze this AI news article:

Title: {article['title']}
Source: {article['source']}
Summary: {article['summary']}

Provide:
1. A 2-3 sentence summary
2. Key insights (1-2 points)
3. Relevance score (1-10)

Format your response as:
SUMMARY: [your summary]
INSIGHTS: [your insights]
SCORE: [score]
""")
                ]
                
                response = llm.invoke(messages)
                ai_analysis = response.content
                
                summary_text = ""
                insights_text = ""
                score = 5
                
                for line in ai_analysis.split('\n'):
                    if line.startswith('SUMMARY:'):
                        summary_text = line.replace('SUMMARY:', '').strip()
                    elif line.startswith('INSIGHTS:'):
                        insights_text = line.replace('INSIGHTS:', '').strip()
                    elif line.startswith('SCORE:'):
                        try:
                            score = int(line.replace('SCORE:', '').strip())
                        except:
                            score = 5
                
                processed_article = {
                    **article,
                    "ai_summary": summary_text or ai_analysis[:200],
                    "ai_insights": insights_text,
                    "relevance_score": score,
                    "processed_at": datetime.now().isoformat(),
                }
                
                processed_articles.append(processed_article)
                summaries.append(summary_text or ai_analysis[:200])
                
            except Exception as e:
                print(f"Error processing article: {e}")
                processed_articles.append({
                    **article,
                    "ai_summary": article["summary"][:200],
                    "ai_insights": "Processing failed",
                    "relevance_score": 5,
                    "processed_at": datetime.now().isoformat(),
                })
        
        state["processed_articles"] = processed_articles
        state["summaries"] = summaries
        print(f"✅ Processed {len(processed_articles)} articles with AI")
        
    except Exception as e:
        print(f"Error in AI processing: {e}")
        state["error"] = str(e)
        state["processed_articles"] = [
            {
                **article,
                "ai_summary": article["summary"][:200],
                "ai_insights": "AI processing unavailable",
                "relevance_score": 5,
                "processed_at": datetime.now().isoformat(),
            }
            for article in state["raw_articles"][:10]
        ]
    
    return state


def create_news_graph() -> StateGraph:
    """Create the LangGraph workflow for AI news processing"""
    
    workflow = StateGraph(NewsState)
    
    workflow.add_node("fetch_news", fetch_news_node)
    workflow.add_node("process_with_ai", process_with_ai_node)
    
    workflow.set_entry_point("fetch_news")
    workflow.add_edge("fetch_news", "process_with_ai")
    workflow.add_edge("process_with_ai", END)
    
    return workflow.compile()


news_graph = create_news_graph()


async def get_ai_news() -> Dict[str, Any]:
    """
    Run the news processing graph and return results
    This function will be traced in LangSmith
    """
    initial_state: NewsState = {
        "raw_articles": [],
        "processed_articles": [],
        "summaries": [],
        "error": "",
    }
    
    result = news_graph.invoke(initial_state)
    
    return {
        "articles": result.get("processed_articles", []),
        "total_count": len(result.get("processed_articles", [])),
        "error": result.get("error", ""),
        "timestamp": datetime.now().isoformat(),
    }
