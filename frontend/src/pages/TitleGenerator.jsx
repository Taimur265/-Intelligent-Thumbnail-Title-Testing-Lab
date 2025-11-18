import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  Sparkles,
  Copy,
  Check,
  BarChart2,
  Lightbulb,
  Loader2,
} from 'lucide-react'
import { titleAPI } from '../services/api'

export default function TitleGenerator() {
  const [topic, setTopic] = useState('')
  const [keywords, setKeywords] = useState('')
  const [style, setStyle] = useState('engaging')
  const [numVariants, setNumVariants] = useState(5)
  const [generatedTitles, setGeneratedTitles] = useState([])
  const [copiedIndex, setCopiedIndex] = useState(null)
  const [analyzedTitle, setAnalyzedTitle] = useState(null)

  const generateMutation = useMutation({
    mutationFn: titleAPI.generate,
    onSuccess: (response) => {
      setGeneratedTitles(response.data.variants)
      toast.success('Titles generated!')
    },
    onError: () => toast.error('Failed to generate titles'),
  })

  const analyzeMutation = useMutation({
    mutationFn: (title) => titleAPI.analyze(title),
    onSuccess: (response) => {
      setAnalyzedTitle(response.data)
    },
    onError: () => toast.error('Failed to analyze title'),
  })

  const handleGenerate = (e) => {
    e.preventDefault()
    if (!topic.trim()) {
      toast.error('Please enter a topic')
      return
    }

    generateMutation.mutate({
      topic,
      keywords: keywords ? keywords.split(',').map((k) => k.trim()) : [],
      style,
      num_variants: numVariants,
    })
  }

  const handleCopy = (title, index) => {
    navigator.clipboard.writeText(title)
    setCopiedIndex(index)
    setTimeout(() => setCopiedIndex(null), 2000)
    toast.success('Copied to clipboard')
  }

  const handleAnalyze = (title) => {
    analyzeMutation.mutate(title)
  }

  const getEmotionColor = (emotion) => {
    const colors = {
      curiosity: 'bg-purple-100 text-purple-700',
      urgency: 'bg-red-100 text-red-700',
      excitement: 'bg-yellow-100 text-yellow-700',
      fear: 'bg-orange-100 text-orange-700',
      desire: 'bg-pink-100 text-pink-700',
    }
    return colors[emotion] || 'bg-gray-100 text-gray-700'
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Title Generator</h1>
        <p className="text-gray-600 mt-1">
          Generate AI-powered title variants optimized for clicks.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Generator Form */}
        <div className="card">
          <h3 className="font-semibold mb-4 flex items-center">
            <Sparkles className="w-4 h-4 mr-2 text-yellow-500" />
            Generate Titles
          </h3>

          <form onSubmit={handleGenerate} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Topic / Video Idea
              </label>
              <textarea
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="input min-h-[80px]"
                placeholder="E.g., How to grow a YouTube channel from 0 subscribers"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Keywords (comma-separated)
              </label>
              <input
                type="text"
                value={keywords}
                onChange={(e) => setKeywords(e.target.value)}
                className="input"
                placeholder="YouTube, growth, subscribers"
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Style
                </label>
                <select
                  value={style}
                  onChange={(e) => setStyle(e.target.value)}
                  className="input"
                >
                  <option value="engaging">Engaging</option>
                  <option value="clickbait">Clickbait</option>
                  <option value="informative">Informative</option>
                  <option value="question">Question</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Variants
                </label>
                <select
                  value={numVariants}
                  onChange={(e) => setNumVariants(parseInt(e.target.value))}
                  className="input"
                >
                  <option value={3}>3</option>
                  <option value={5}>5</option>
                  <option value={8}>8</option>
                  <option value={10}>10</option>
                </select>
              </div>
            </div>

            <button
              type="submit"
              disabled={generateMutation.isPending}
              className="btn btn-primary w-full flex items-center justify-center"
            >
              {generateMutation.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 mr-2" />
                  Generate Titles
                </>
              )}
            </button>
          </form>
        </div>

        {/* Analysis Panel */}
        {analyzedTitle && (
          <div className="card">
            <h3 className="font-semibold mb-4 flex items-center">
              <BarChart2 className="w-4 h-4 mr-2" />
              Title Analysis
            </h3>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="p-3 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Characters</p>
                  <p className="text-xl font-bold">
                    {analyzedTitle.character_count}
                  </p>
                </div>
                <div className="p-3 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Words</p>
                  <p className="text-xl font-bold">
                    {analyzedTitle.word_count}
                  </p>
                </div>
              </div>

              <div>
                <p className="text-sm font-medium text-gray-700 mb-2">
                  Emotion Scores
                </p>
                <div className="flex flex-wrap gap-2">
                  {Object.entries(analyzedTitle.emotion_scores || {})
                    .filter(([, score]) => score > 0.3)
                    .map(([emotion, score]) => (
                      <span
                        key={emotion}
                        className={`px-2 py-1 text-xs rounded-full ${getEmotionColor(
                          emotion
                        )}`}
                      >
                        {emotion}: {(score * 100).toFixed(0)}%
                      </span>
                    ))}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">Readability</p>
                  <div className="flex items-center">
                    <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-primary-500"
                        style={{
                          width: `${analyzedTitle.readability_score * 100}%`,
                        }}
                      />
                    </div>
                    <span className="ml-2 text-sm font-medium">
                      {(analyzedTitle.readability_score * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
                <div>
                  <p className="text-sm text-gray-500">SEO Score</p>
                  <div className="flex items-center">
                    <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-green-500"
                        style={{
                          width: `${analyzedTitle.seo_score * 100}%`,
                        }}
                      />
                    </div>
                    <span className="ml-2 text-sm font-medium">
                      {(analyzedTitle.seo_score * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
              </div>

              {analyzedTitle.suggestions?.length > 0 && (
                <div>
                  <p className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                    <Lightbulb className="w-4 h-4 mr-1 text-yellow-500" />
                    Suggestions
                  </p>
                  <ul className="space-y-2">
                    {analyzedTitle.suggestions.map((suggestion, i) => (
                      <li
                        key={i}
                        className="text-sm text-gray-600 flex items-start"
                      >
                        <span className="text-primary-500 mr-2">•</span>
                        {suggestion}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Generated Titles */}
      {generatedTitles.length > 0 && (
        <div className="card">
          <h3 className="font-semibold mb-4">Generated Titles</h3>
          <div className="space-y-3">
            {generatedTitles.map((item, index) => (
              <div
                key={index}
                className="p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{item.title}</p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-xs text-gray-500">
                        {item.character_count} chars
                      </span>
                      {Object.entries(item.emotion_scores || {})
                        .filter(([, score]) => score > 0.5)
                        .slice(0, 2)
                        .map(([emotion]) => (
                          <span
                            key={emotion}
                            className={`px-2 py-0.5 text-xs rounded-full ${getEmotionColor(
                              emotion
                            )}`}
                          >
                            {emotion}
                          </span>
                        ))}
                    </div>
                  </div>
                  <div className="flex gap-2 ml-4">
                    <button
                      onClick={() => handleAnalyze(item.title)}
                      className="p-2 text-gray-500 hover:text-primary-600 hover:bg-primary-50 rounded"
                      title="Analyze"
                    >
                      <BarChart2 className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleCopy(item.title, index)}
                      className="p-2 text-gray-500 hover:text-primary-600 hover:bg-primary-50 rounded"
                      title="Copy"
                    >
                      {copiedIndex === index ? (
                        <Check className="w-4 h-4 text-green-500" />
                      ) : (
                        <Copy className="w-4 h-4" />
                      )}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
