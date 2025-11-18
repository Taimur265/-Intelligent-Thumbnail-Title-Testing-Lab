import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Plus, MoreVertical, Play, Trash2, Trophy } from 'lucide-react'
import toast from 'react-hot-toast'
import { titlesApi } from '../services/api'
import type { TitleTest } from '../types'
import clsx from 'clsx'

export default function TitleTests() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [openMenu, setOpenMenu] = useState<number | null>(null)

  const { data: tests, isLoading } = useQuery<TitleTest[]>({
    queryKey: ['title-tests', statusFilter],
    queryFn: async () => {
      const response = await titlesApi.listTests({
        status_filter: statusFilter || undefined,
      })
      return response.data
    },
  })

  const startTestMutation = useMutation({
    mutationFn: (testId: number) => titlesApi.startTest(testId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['title-tests'] })
      toast.success('Test started!')
    },
    onError: () => {
      toast.error('Failed to start test')
    },
  })

  const deleteTestMutation = useMutation({
    mutationFn: (testId: number) => titlesApi.deleteTest(testId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['title-tests'] })
      toast.success('Test deleted')
    },
    onError: () => {
      toast.error('Failed to delete test')
    },
  })

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-700'
      case 'completed':
        return 'bg-blue-100 text-blue-700'
      case 'paused':
        return 'bg-yellow-100 text-yellow-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Title Tests</h1>
          <p className="text-gray-500">Manage your A/B tests for video titles</p>
        </div>
        <Link to="/titles/generator" className="btn btn-primary flex items-center">
          <Plus size={20} className="mr-2" />
          Generate Titles
        </Link>
      </div>

      {/* Filters */}
      <div className="flex gap-2">
        {['', 'draft', 'active', 'completed'].map((status) => (
          <button
            key={status || 'all'}
            onClick={() => setStatusFilter(status)}
            className={clsx(
              'px-4 py-2 text-sm font-medium rounded-lg transition-colors',
              statusFilter === status
                ? 'bg-primary-100 text-primary-700'
                : 'bg-white text-gray-600 hover:bg-gray-100'
            )}
          >
            {status || 'All'}
          </button>
        ))}
      </div>

      {/* Tests List */}
      {isLoading ? (
        <div className="text-center py-12 text-gray-500">Loading tests...</div>
      ) : tests && tests.length > 0 ? (
        <div className="space-y-4">
          {tests.map((test) => (
            <div key={test.id} className="card">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="font-semibold text-gray-900">{test.name}</h3>
                  <p className="text-sm text-gray-500">
                    {test.variants.length} variants
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(test.status)}`}>
                    {test.status}
                  </span>
                  <div className="relative">
                    <button
                      onClick={() => setOpenMenu(openMenu === test.id ? null : test.id)}
                      className="p-1 hover:bg-gray-100 rounded"
                    >
                      <MoreVertical size={18} className="text-gray-500" />
                    </button>

                    {openMenu === test.id && (
                      <div className="absolute right-0 mt-1 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-10">
                        {test.status === 'draft' && (
                          <button
                            onClick={() => {
                              startTestMutation.mutate(test.id)
                              setOpenMenu(null)
                            }}
                            className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                          >
                            <Play size={16} className="mr-2" />
                            Start Test
                          </button>
                        )}
                        <button
                          onClick={() => {
                            if (confirm('Delete this test?')) {
                              deleteTestMutation.mutate(test.id)
                            }
                            setOpenMenu(null)
                          }}
                          className="flex items-center w-full px-4 py-2 text-sm text-red-600 hover:bg-gray-100"
                        >
                          <Trash2 size={16} className="mr-2" />
                          Delete
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Variants */}
              <div className="space-y-2">
                {test.variants.map((variant) => (
                  <div
                    key={variant.id}
                    className={clsx(
                      'p-3 rounded-lg',
                      variant.is_winner
                        ? 'bg-green-50 border border-green-200'
                        : 'bg-gray-50'
                    )}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        {variant.is_winner && (
                          <Trophy size={16} className="text-green-600" />
                        )}
                        <span className="font-medium text-gray-900">
                          {variant.name}
                        </span>
                      </div>
                      {variant.predicted_ctr && (
                        <span className="text-sm text-gray-500">
                          Predicted: {variant.predicted_ctr}%
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-700 mt-1">
                      {variant.title_text}
                    </p>
                    <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
                      <span>{variant.character_count} chars</span>
                      {variant.emotion_scores && (
                        <>
                          <span>
                            Curiosity: {Math.round((variant.emotion_scores.curiosity || 0) * 100)}%
                          </span>
                          <span>
                            Excitement: {Math.round((variant.emotion_scores.excitement || 0) * 100)}%
                          </span>
                        </>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 mb-4">No title tests found</p>
          <Link to="/titles/generator" className="btn btn-primary">
            Generate your first titles
          </Link>
        </div>
      )}
    </div>
  )
}
