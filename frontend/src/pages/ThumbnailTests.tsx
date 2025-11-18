import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Plus, MoreVertical, Play, Pause, Trash2, BarChart2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { thumbnailsApi } from '../services/api'
import type { ThumbnailTest } from '../types'
import clsx from 'clsx'

export default function ThumbnailTests() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState<string>('')
  const [openMenu, setOpenMenu] = useState<number | null>(null)

  const { data: tests, isLoading } = useQuery<ThumbnailTest[]>({
    queryKey: ['thumbnail-tests', statusFilter],
    queryFn: async () => {
      const response = await thumbnailsApi.listTests({
        status_filter: statusFilter || undefined,
      })
      return response.data
    },
  })

  const startTestMutation = useMutation({
    mutationFn: (testId: number) => thumbnailsApi.startTest(testId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['thumbnail-tests'] })
      toast.success('Test started!')
    },
    onError: () => {
      toast.error('Failed to start test')
    },
  })

  const deleteTestMutation = useMutation({
    mutationFn: (testId: number) => thumbnailsApi.deleteTest(testId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['thumbnail-tests'] })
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
      case 'draft':
        return 'bg-gray-100 text-gray-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Thumbnail Tests</h1>
          <p className="text-gray-500">Manage your A/B tests for thumbnails</p>
        </div>
        <Link to="/thumbnails/editor" className="btn btn-primary flex items-center">
          <Plus size={20} className="mr-2" />
          New Test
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

      {/* Tests Grid */}
      {isLoading ? (
        <div className="text-center py-12 text-gray-500">Loading tests...</div>
      ) : tests && tests.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {tests.map((test) => (
            <div key={test.id} className="card">
              {/* Variants preview */}
              <div className="flex gap-2 mb-4">
                {test.variants.slice(0, 3).map((variant) => (
                  <div
                    key={variant.id}
                    className="w-20 h-12 bg-gray-100 rounded overflow-hidden"
                  >
                    {variant.thumbnail_url || variant.image_url ? (
                      <img
                        src={variant.thumbnail_url || variant.image_url}
                        alt={variant.name}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-gray-400 text-xs">
                        No image
                      </div>
                    )}
                  </div>
                ))}
                {test.variants.length > 3 && (
                  <div className="w-20 h-12 bg-gray-100 rounded flex items-center justify-center text-gray-500 text-sm">
                    +{test.variants.length - 3}
                  </div>
                )}
              </div>

              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900">{test.name}</h3>
                  <p className="text-sm text-gray-500">
                    {test.variants.length} variants
                  </p>
                </div>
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
                      <Link
                        to={`/analytics?testId=${test.id}`}
                        className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                        onClick={() => setOpenMenu(null)}
                      >
                        <BarChart2 size={16} className="mr-2" />
                        View Analytics
                      </Link>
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

              <div className="mt-4 flex items-center justify-between">
                <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(test.status)}`}>
                  {test.status}
                </span>
                {test.status === 'completed' && test.winner_variant_id && (
                  <span className="text-xs text-green-600 font-medium">
                    Winner: {test.variants.find(v => v.id === test.winner_variant_id)?.name}
                  </span>
                )}
              </div>

              <Link
                to={`/thumbnails/editor/${test.id}`}
                className="mt-4 block text-center text-sm text-primary-600 hover:text-primary-500 font-medium"
              >
                View Details
              </Link>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 mb-4">No thumbnail tests found</p>
          <Link to="/thumbnails/editor" className="btn btn-primary">
            Create your first test
          </Link>
        </div>
      )}
    </div>
  )
}
