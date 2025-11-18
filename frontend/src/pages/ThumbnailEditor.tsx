import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  Upload,
  Wand2,
  Trash2,
  Plus,
  Save,
  Play,
  AlertCircle
} from 'lucide-react'
import toast from 'react-hot-toast'
import { thumbnailsApi } from '../services/api'
import type { CTRPrediction } from '../types'
import clsx from 'clsx'

interface Variant {
  id: string
  name: string
  image_url: string
  elements: Record<string, unknown>
  prediction?: CTRPrediction
}

export default function ThumbnailEditor() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [testName, setTestName] = useState('')
  const [variants, setVariants] = useState<Variant[]>([])
  const [selectedVariant, setSelectedVariant] = useState<string | null>(null)

  const uploadMutation = useMutation({
    mutationFn: (file: File) => thumbnailsApi.upload(file),
    onSuccess: (response) => {
      const newVariant: Variant = {
        id: crypto.randomUUID(),
        name: `Variant ${String.fromCharCode(65 + variants.length)}`,
        image_url: response.data.image_url,
        elements: response.data.elements,
      }
      setVariants([...variants, newVariant])
      setSelectedVariant(newVariant.id)
      toast.success('Image uploaded!')
    },
    onError: () => {
      toast.error('Failed to upload image')
    },
  })

  const predictMutation = useMutation({
    mutationFn: (variant: Variant) =>
      thumbnailsApi.predict({
        image_url: variant.image_url,
        elements: variant.elements,
      }),
    onSuccess: (response, variant) => {
      setVariants(
        variants.map((v) =>
          v.id === variant.id ? { ...v, prediction: response.data } : v
        )
      )
    },
    onError: () => {
      toast.error('Failed to get prediction')
    },
  })

  const createTestMutation = useMutation({
    mutationFn: () =>
      thumbnailsApi.createTest({
        name: testName,
        variants: variants.map((v, i) => ({
          name: v.name,
          image_url: v.image_url,
          elements: v.elements,
          is_control: i === 0,
        })),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['thumbnail-tests'] })
      toast.success('Test created!')
      navigate('/thumbnails')
    },
    onError: () => {
      toast.error('Failed to create test')
    },
  })

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      acceptedFiles.forEach((file) => {
        uploadMutation.mutate(file)
      })
    },
    [uploadMutation, variants]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.webp'],
    },
    maxFiles: 4,
  })

  const removeVariant = (id: string) => {
    setVariants(variants.filter((v) => v.id !== id))
    if (selectedVariant === id) {
      setSelectedVariant(variants[0]?.id || null)
    }
  }

  const getPrediction = (variant: Variant) => {
    predictMutation.mutate(variant)
  }

  const currentVariant = variants.find((v) => v.id === selectedVariant)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Thumbnail Editor</h1>
          <p className="text-gray-500">Create and test your thumbnails</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => createTestMutation.mutate()}
            disabled={!testName || variants.length < 2 || createTestMutation.isPending}
            className="btn btn-primary flex items-center"
          >
            <Save size={18} className="mr-2" />
            Save Test
          </button>
        </div>
      </div>

      {/* Test Name */}
      <div className="card">
        <label className="label">Test Name</label>
        <input
          type="text"
          value={testName}
          onChange={(e) => setTestName(e.target.value)}
          className="input"
          placeholder="e.g., Video Title Experiment"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Variants Panel */}
        <div className="lg:col-span-1 space-y-4">
          <h2 className="font-semibold text-gray-900">Variants</h2>

          {/* Upload Zone */}
          <div
            {...getRootProps()}
            className={clsx(
              'border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors',
              isDragActive
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-300 hover:border-primary-400'
            )}
          >
            <input {...getInputProps()} />
            <Upload className="mx-auto h-8 w-8 text-gray-400 mb-2" />
            <p className="text-sm text-gray-600">
              {isDragActive
                ? 'Drop images here'
                : 'Drag & drop or click to upload'}
            </p>
            <p className="text-xs text-gray-500 mt-1">
              JPEG, PNG, WebP (max 10MB)
            </p>
          </div>

          {/* Variants List */}
          <div className="space-y-3">
            {variants.map((variant) => (
              <div
                key={variant.id}
                onClick={() => setSelectedVariant(variant.id)}
                className={clsx(
                  'card cursor-pointer transition-all',
                  selectedVariant === variant.id
                    ? 'ring-2 ring-primary-500'
                    : 'hover:shadow-md'
                )}
              >
                <div className="flex items-center gap-3">
                  <div className="w-16 h-9 bg-gray-100 rounded overflow-hidden flex-shrink-0">
                    <img
                      src={variant.image_url}
                      alt={variant.name}
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm text-gray-900 truncate">
                      {variant.name}
                    </p>
                    {variant.prediction && (
                      <p className="text-xs text-gray-500">
                        CTR: {variant.prediction.predicted_ctr}%
                      </p>
                    )}
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      removeVariant(variant.id)
                    }}
                    className="p-1 text-gray-400 hover:text-red-500"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {variants.length > 0 && variants.length < 4 && (
            <button
              {...getRootProps()}
              className="w-full btn btn-secondary flex items-center justify-center"
            >
              <Plus size={18} className="mr-2" />
              Add Variant
            </button>
          )}
        </div>

        {/* Preview & Analysis */}
        <div className="lg:col-span-2">
          {currentVariant ? (
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-gray-900">
                  {currentVariant.name}
                </h3>
                <button
                  onClick={() => getPrediction(currentVariant)}
                  disabled={predictMutation.isPending}
                  className="btn btn-secondary flex items-center"
                >
                  <Wand2 size={18} className="mr-2" />
                  Analyze
                </button>
              </div>

              {/* Image Preview */}
              <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden mb-6">
                <img
                  src={currentVariant.image_url}
                  alt={currentVariant.name}
                  className="w-full h-full object-contain"
                />
              </div>

              {/* Prediction Results */}
              {currentVariant.prediction && (
                <div className="space-y-4">
                  <div className="flex items-center gap-4">
                    <div className="flex-1 bg-gray-50 rounded-lg p-4">
                      <p className="text-sm text-gray-500">Predicted CTR</p>
                      <p className="text-2xl font-bold text-primary-600">
                        {currentVariant.prediction.predicted_ctr}%
                      </p>
                    </div>
                    <div className="flex-1 bg-gray-50 rounded-lg p-4">
                      <p className="text-sm text-gray-500">Confidence</p>
                      <p className="text-2xl font-bold text-gray-900">
                        {Math.round(currentVariant.prediction.confidence * 100)}%
                      </p>
                    </div>
                    <div className="flex-1 bg-gray-50 rounded-lg p-4">
                      <p className="text-sm text-gray-500">vs Average</p>
                      <p
                        className={clsx(
                          'text-2xl font-bold',
                          currentVariant.prediction.comparison_to_average > 0
                            ? 'text-green-600'
                            : 'text-red-600'
                        )}
                      >
                        {currentVariant.prediction.comparison_to_average > 0 ? '+' : ''}
                        {currentVariant.prediction.comparison_to_average}%
                      </p>
                    </div>
                  </div>

                  {/* Suggestions */}
                  {currentVariant.prediction.improvement_suggestions.length > 0 && (
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">
                        Improvement Suggestions
                      </h4>
                      <div className="space-y-2">
                        {currentVariant.prediction.improvement_suggestions.map(
                          (suggestion, i) => (
                            <div
                              key={i}
                              className={clsx(
                                'p-3 rounded-lg flex items-start gap-3',
                                suggestion.priority === 'high'
                                  ? 'bg-red-50'
                                  : suggestion.priority === 'medium'
                                  ? 'bg-yellow-50'
                                  : 'bg-gray-50'
                              )}
                            >
                              <AlertCircle
                                size={18}
                                className={clsx(
                                  'flex-shrink-0 mt-0.5',
                                  suggestion.priority === 'high'
                                    ? 'text-red-500'
                                    : suggestion.priority === 'medium'
                                    ? 'text-yellow-500'
                                    : 'text-gray-400'
                                )}
                              />
                              <div>
                                <p className="text-sm text-gray-700">
                                  {suggestion.message}
                                </p>
                                <p className="text-xs text-gray-500 mt-1">
                                  Potential: +{suggestion.potential_improvement}% CTR
                                </p>
                              </div>
                            </div>
                          )
                        )}
                      </div>
                    </div>
                  )}

                  {/* Element Scores */}
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">
                      Element Scores
                    </h4>
                    <div className="grid grid-cols-2 gap-3">
                      {Object.entries(currentVariant.prediction.element_scores).map(
                        ([key, value]) => (
                          <div key={key} className="bg-gray-50 rounded-lg p-3">
                            <div className="flex items-center justify-between mb-1">
                              <span className="text-sm capitalize text-gray-600">
                                {key}
                              </span>
                              <span className="text-sm font-medium">{value}/100</span>
                            </div>
                            <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-primary-500 rounded-full"
                                style={{ width: `${value}%` }}
                              />
                            </div>
                          </div>
                        )
                      )}
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="card flex items-center justify-center h-96">
              <div className="text-center">
                <Upload className="mx-auto h-12 w-12 text-gray-300 mb-4" />
                <p className="text-gray-500">Upload thumbnails to get started</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
