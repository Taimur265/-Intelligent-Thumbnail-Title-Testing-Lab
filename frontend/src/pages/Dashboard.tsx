import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  TrendingUp,
  Eye,
  MousePointerClick,
  Target,
  Plus,
  ArrowRight
} from 'lucide-react'
import { analyticsApi, thumbnailsApi } from '../services/api'
import type { DashboardStats, ThumbnailTest } from '../types'

export default function Dashboard() {
  const { data: stats, isLoading: statsLoading } = useQuery<DashboardStats>({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await analyticsApi.getDashboard()
      return response.data
    },
  })

  const { data: recentTests, isLoading: testsLoading } = useQuery<ThumbnailTest[]>({
    queryKey: ['recent-tests'],
    queryFn: async () => {
      const response = await thumbnailsApi.listTests({ limit: 5 })
      return response.data
    },
  })

  const statCards = [
    {
      name: 'Active Tests',
      value: stats ? stats.active_tests.thumbnails + stats.active_tests.titles : 0,
      icon: Target,
      color: 'bg-blue-500',
    },
    {
      name: 'Total Impressions',
      value: stats?.total_impressions?.toLocaleString() || '0',
      icon: Eye,
      color: 'bg-green-500',
    },
    {
      name: 'Total Clicks',
      value: stats?.total_clicks?.toLocaleString() || '0',
      icon: MousePointerClick,
      color: 'bg-purple-500',
    },
    {
      name: 'Average CTR',
      value: `${stats?.average_ctr || 0}%`,
      icon: TrendingUp,
      color: 'bg-orange-500',
    },
  ]

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500">Monitor your thumbnail and title tests</p>
        </div>
        <Link
          to="/thumbnails/editor"
          className="btn btn-primary flex items-center"
        >
          <Plus size={20} className="mr-2" />
          New Test
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => (
          <div key={stat.name} className="card">
            <div className="flex items-center">
              <div className={`p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                <p className="text-2xl font-bold text-gray-900">
                  {statsLoading ? '...' : stat.value}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link
          to="/thumbnails/editor"
          className="card hover:border-primary-500 hover:shadow-md transition-all group"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            Create Thumbnail Test
          </h3>
          <p className="text-gray-500 mb-4">
            Upload or generate thumbnails and start A/B testing
          </p>
          <span className="text-primary-600 font-medium flex items-center group-hover:underline">
            Get started
            <ArrowRight size={16} className="ml-1" />
          </span>
        </Link>

        <Link
          to="/titles/generator"
          className="card hover:border-primary-500 hover:shadow-md transition-all group"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            Generate Titles
          </h3>
          <p className="text-gray-500 mb-4">
            Use AI to generate engaging title variants
          </p>
          <span className="text-primary-600 font-medium flex items-center group-hover:underline">
            Generate titles
            <ArrowRight size={16} className="ml-1" />
          </span>
        </Link>

        <Link
          to="/analytics"
          className="card hover:border-primary-500 hover:shadow-md transition-all group"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            View Analytics
          </h3>
          <p className="text-gray-500 mb-4">
            Analyze performance and discover insights
          </p>
          <span className="text-primary-600 font-medium flex items-center group-hover:underline">
            View analytics
            <ArrowRight size={16} className="ml-1" />
          </span>
        </Link>
      </div>

      {/* Recent Tests */}
      <div className="card">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold text-gray-900">Recent Tests</h2>
          <Link
            to="/thumbnails"
            className="text-primary-600 hover:text-primary-500 text-sm font-medium"
          >
            View all
          </Link>
        </div>

        {testsLoading ? (
          <div className="text-center py-8 text-gray-500">Loading...</div>
        ) : recentTests && recentTests.length > 0 ? (
          <div className="space-y-4">
            {recentTests.map((test) => (
              <div
                key={test.id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
              >
                <div>
                  <h3 className="font-medium text-gray-900">{test.name}</h3>
                  <p className="text-sm text-gray-500">
                    {test.variants.length} variants
                  </p>
                </div>
                <div className="flex items-center space-x-4">
                  <span
                    className={`px-2 py-1 text-xs font-medium rounded-full ${
                      test.status === 'active'
                        ? 'bg-green-100 text-green-700'
                        : test.status === 'completed'
                        ? 'bg-blue-100 text-blue-700'
                        : 'bg-gray-100 text-gray-700'
                    }`}
                  >
                    {test.status}
                  </span>
                  <Link
                    to={`/thumbnails/editor/${test.id}`}
                    className="text-primary-600 hover:text-primary-500"
                  >
                    <ArrowRight size={18} />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-gray-500 mb-4">No tests yet</p>
            <Link to="/thumbnails/editor" className="btn btn-primary">
              Create your first test
            </Link>
          </div>
        )}
      </div>
    </div>
  )
}
