import { useState, useEffect } from 'react'
import { Newspaper, RefreshCw, Sparkles, TrendingUp, Calendar, ExternalLink } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'

interface Article {
  title: string
  link: string
  published: string
  summary: string
  source: string
  ai_summary: string
  ai_insights: string
  relevance_score: number
  processed_at: string
}

interface NewsResponse {
  articles: Article[]
  total_count: number
  error: string
  timestamp: string
}

function App() {
  const [news, setNews] = useState<NewsResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

  const fetchNews = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch(`${API_URL}/api/news`)
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      const data = await response.json()
      setNews(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch news')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchNews()
  }, [])

  const getScoreColor = (score: number) => {
    if (score >= 8) return 'bg-green-500'
    if (score >= 6) return 'bg-blue-500'
    if (score >= 4) return 'bg-yellow-500'
    return 'bg-gray-500'
  }

  const formatDate = (dateString: string) => {
    try {
      return new Date(dateString).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      })
    } catch {
      return dateString
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <header className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-3">
              <div className="p-3 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl shadow-lg">
                <Newspaper className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-slate-900">AI News Hub</h1>
                <p className="text-slate-600 flex items-center gap-2 mt-1">
                  <Sparkles className="w-4 h-4" />
                  Powered by LangGraph & LangSmith
                </p>
              </div>
            </div>
            <Button
              onClick={fetchNews}
              disabled={loading}
              className="bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700"
            >
              <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              Refresh News
            </Button>
          </div>

          {news && (
            <div className="flex items-center gap-4 text-sm text-slate-600">
              <div className="flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                <span>{news.total_count} articles processed</span>
              </div>
              <div className="flex items-center gap-2">
                <Calendar className="w-4 h-4" />
                <span>Updated {formatDate(news.timestamp)}</span>
              </div>
            </div>
          )}
        </header>

        {error && (
          <Alert className="mb-6 border-red-200 bg-red-50">
            <AlertTitle className="text-red-800">Error</AlertTitle>
            <AlertDescription className="text-red-700">{error}</AlertDescription>
          </Alert>
        )}

        {loading && !news && (
          <div className="flex flex-col items-center justify-center py-20">
            <RefreshCw className="w-12 h-12 text-blue-500 animate-spin mb-4" />
            <p className="text-slate-600 text-lg">Fetching latest AI news...</p>
            <p className="text-slate-500 text-sm mt-2">Processing with LangGraph</p>
          </div>
        )}

        {news && news.articles.length > 0 && (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-2">
            {news.articles.map((article, index) => (
              <Card key={index} className="hover:shadow-xl transition-shadow duration-300 border-slate-200">
                <CardHeader>
                  <div className="flex items-start justify-between gap-4 mb-2">
                    <CardTitle className="text-xl leading-tight hover:text-blue-600 transition-colors">
                      <a href={article.link} target="_blank" rel="noopener noreferrer" className="flex items-start gap-2">
                        {article.title}
                        <ExternalLink className="w-4 h-4 flex-shrink-0 mt-1" />
                      </a>
                    </CardTitle>
                    <Badge className={`${getScoreColor(article.relevance_score)} text-white flex-shrink-0`}>
                      {article.relevance_score}/10
                    </Badge>
                  </div>
                  <CardDescription className="flex items-center gap-2 text-sm">
                    <span className="font-medium">{article.source}</span>
                    <span>•</span>
                    <span>{formatDate(article.published)}</span>
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-sm font-semibold text-blue-600">
                      <Sparkles className="w-4 h-4" />
                      AI Summary
                    </div>
                    <p className="text-slate-700 leading-relaxed">{article.ai_summary}</p>
                  </div>

                  {article.ai_insights && (
                    <div className="space-y-2 pt-3 border-t border-slate-200">
                      <div className="flex items-center gap-2 text-sm font-semibold text-purple-600">
                        <TrendingUp className="w-4 h-4" />
                        Key Insights
                      </div>
                      <p className="text-slate-600 text-sm leading-relaxed">{article.ai_insights}</p>
                    </div>
                  )}

                  <div className="pt-3 border-t border-slate-200">
                    <a
                      href={article.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-600 hover:text-blue-700 font-medium inline-flex items-center gap-1"
                    >
                      Read full article
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {news && news.articles.length === 0 && !loading && (
          <div className="text-center py-20">
            <Newspaper className="w-16 h-16 text-slate-300 mx-auto mb-4" />
            <p className="text-slate-600 text-lg">No articles found</p>
            <Button onClick={fetchNews} className="mt-4">
              Try Again
            </Button>
          </div>
        )}

        <footer className="mt-12 pt-8 border-t border-slate-200 text-center text-sm text-slate-500">
          <p>Built with LangGraph, LangSmith, FastAPI, and React</p>
          <p className="mt-2">Traces available in LangSmith project: learn_langsmith_multi_agent_devin</p>
        </footer>
      </div>
    </div>
  )
}

export default App
