import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { Wand2, Save, Plus, X, Sparkles } from 'lucide-react'
import toast from 'react-hot-toast'
import { titlesApi } from '../services/api'
import clsx from 'clsx'

interface GeneratedTitle {
  text: string
  emotion_scores: Record<string, number>
  keywords: string[]
  selected: boolean
}

export default function TitleGenerator() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const [topic, setTopic] = useState('')
  const [keywords, setKeywords] = useState<string[]>([])
  const [keywordInput, setKeywordInput] = useState('')
  const [style, setStyle] = useState('engaging')
  const [numVariants, setNumVariants] = useState(5)
  const [targetEmotion, setTargetEmotion] = useState('')
  const [generatedTitles, setGeneratedTitles] = useState<GeneratedTitle[]>([])
  const [testName, setTestName] = useState('')

  const generateMutation = useMutation({
    mutationFn: () =>
      titlesApi.generate({
        topic,
        keywords,
        style,
        num_variants: numVariants,
        target_emotion: targetEmotion || undefined,
      }),
    onSuccess: (response) => {
      const titles = response.data.titles.map((t: Omit<GeneratedTitle, 'selected'>) => ({
        ...t,
        selected: false,
      }))
      setGeneratedTitles(titles)
      toast.success(`Generated ${titles.length} titles!`)
    },
    onError: () => {
      toast.error('Failed to generate titles')
    },
  })

  const createTestMutation = useMutation({
    mutationFn: () => {
      const selectedTitles = generatedTitles.filter((t) => t.selected)
      return titlesApi.createTest({
        name: testName,
        variants: selectedTitles.map((t, i) => ({
          name: `Variant ${String.fromCharCode(65 + i)}`,
          title_text: t.text,
          is_control: i === 0,
        })),
      })
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['title-tests'] })
      toast.success('Test created!')
      navigate('/titles')
    },
    onError: () => {
      toast.error('Failed to create test')
    },
  })

  const addKeyword = () => {
    if (keywordInput && !keywords.includes(keywordInput)) {
      setKeywords([...keywords, keywordInput])
      setKeywordInput('')
    }
  }

  const removeKeyword = (keyword: string) => {
    setKeywords(keywords.filter((k) => k !== keyword))
  }

  const toggleTitleSelection = (index: number) => {
    setGeneratedTitles(
      generatedTitles.map((t, i) =>
        i === index ? { ...t, selected: !t.selected } : t
      )
    )
  }

  const selectedCount = generatedTitles.filter((t) => t.selected).length

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Title Generator</h1>
        <p className="text-gray-500">Generate engaging video titles with AI</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input Panel */}
        <div className="space-y-6">
          <div className="card">
            <h2 className="font-semibold text-gray-900 mb-4">Generation Settings</h2>

            <div className="space-y-4">
              <div>
                <label className="label">Topic / Video Concept</label>
                <textarea
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  className="input min-h-[100px]"
                  placeholder="Describe your video topic..."
                />
              </div>

              <div>
                <label className="label">Keywords (optional)</label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={keywordInput}
                    onChange={(e) => setKeywordInput(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && addKeyword()}
                    className="input flex-1"
                    placeholder="Add keyword"
                  />
                  <button onClick={addKeyword} className="btn btn-secondary">
                    <Plus size={18} />
                  </button>
                </div>
                {keywords.length > 0 && (
                  <div className="flex flex-wrap gap-2 mt-2">
                    {keywords.map((kw) => (
                      <span
                        key={kw}
                        className="px-2 py-1 bg-gray-100 rounded-full text-sm flex items-center gap-1"
                      >
                        {kw}
                        <button onClick={() => removeKeyword(kw)}>
                          <X size={14} className="text-gray-500" />
                        </button>
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <label className="label">Style</label>
                <select
                  value={style}
                  onChange={(e) => setStyle(e.target.value)}
                  className="input"
                >
                  <option value="engaging">Engaging</option>
                  <option value="informative">Informative</option>
                  <option value="clickbait">Clickbait</option>
                  <option value="professional">Professional</option>
                </select>
              </div>

              <div>
                <label className="label">Target Emotion (optional)</label>
                <select
                  value={targetEmotion}
                  onChange={(e) => setTargetEmotion(e.target.value)}
                  className="input"
                >
                  <option value="">None</option>
                  <option value="curiosity">Curiosity</option>
                  <option value="urgency">Urgency</option>
                  <option value="excitement">Excitement</option>
                </select>
              </div>

              <div>
                <label className="label">Number of Variants</label>
                <input
                  type="number"
                  min={1}
                  max={10}
                  value={numVariants}
                  onChange={(e) => setNumVariants(parseInt(e.target.value))}
                  className="input"
                />
              </div>

              <button
                onClick={() => generateMutation.mutate()}
                disabled={!topic || generateMutation.isPending}
                className="btn btn-primary w-full flex items-center justify-center"
              >
                <Wand2 size={18} className="mr-2" />
                {generateMutation.isPending ? 'Generating...' : 'Generate Titles'}
              </button>
            </div>
          </div>
        </div>

        {/* Results Panel */}
        <div className="space-y-4">
          {generatedTitles.length > 0 ? (
            <>
              <div className="flex items-center justify-between">
                <h2 className="font-semibold text-gray-900">
                  Generated Titles
                  {selectedCount > 0 && (
                    <span className="text-primary-600 ml-2">
                      ({selectedCount} selected)
                    </span>
                  )}
                </h2>
              </div>

              <div className="space-y-3">
                {generatedTitles.map((title, index) => (
                  <div
                    key={index}
                    onClick={() => toggleTitleSelection(index)}
                    className={clsx(
                      'card cursor-pointer transition-all',
                      title.selected
                        ? 'ring-2 ring-primary-500 bg-primary-50'
                        : 'hover:shadow-md'
                    )}
                  >
                    <div className="flex items-start gap-3">
                      <input
                        type="checkbox"
                        checked={title.selected}
                        onChange={() => {}}
                        className="mt-1 h-4 w-4 text-primary-600 rounded"
                      />
                      <div className="flex-1">
                        <p className="font-medium text-gray-900">{title.text}</p>
                        <div className="flex flex-wrap gap-2 mt-2">
                          {Object.entries(title.emotion_scores).map(
                            ([emotion, score]) => (
                              <span
                                key={emotion}
                                className="px-2 py-0.5 bg-gray-100 rounded text-xs text-gray-600"
                              >
                                {emotion}: {Math.round(score * 100)}%
                              </span>
                            )
                          )}
                        </div>
                        {title.keywords.length > 0 && (
                          <div className="flex items-center gap-1 mt-2 text-xs text-gray-500">
                            <Sparkles size={12} />
                            {title.keywords.join(', ')}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Save as Test */}
              {selectedCount >= 2 && (
                <div className="card bg-primary-50 border-primary-200">
                  <h3 className="font-medium text-gray-900 mb-3">
                    Create A/B Test
                  </h3>
                  <div className="flex gap-3">
                    <input
                      type="text"
                      value={testName}
                      onChange={(e) => setTestName(e.target.value)}
                      className="input flex-1"
                      placeholder="Test name"
                    />
                    <button
                      onClick={() => createTestMutation.mutate()}
                      disabled={!testName || createTestMutation.isPending}
                      className="btn btn-primary flex items-center"
                    >
                      <Save size={18} className="mr-2" />
                      Save
                    </button>
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="card flex items-center justify-center h-96">
              <div className="text-center">
                <Wand2 className="mx-auto h-12 w-12 text-gray-300 mb-4" />
                <p className="text-gray-500">
                  Enter a topic and generate titles
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
