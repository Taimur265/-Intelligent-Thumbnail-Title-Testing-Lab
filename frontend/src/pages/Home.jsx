import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  FlaskConical,
  TrendingUp,
  Image,
  Zap,
  ArrowRight,
  Plus,
} from 'lucide-react'
import { analyticsAPI, testAPI } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function Home() {
  const { user } = useAuth()

  const { data: summary } = useQuery({
    queryKey: ['analytics-summary'],
    queryFn: () => analyticsAPI.getSummary().then((res) => res.data),
  })

  const { data: recentTests } = useQuery({
    queryKey: ['recent-tests'],
    queryFn: () => testAPI.listThumbnailTests().then((res) => res.data.slice(0, 5)),
  })

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.username}!
        </h1>
        <p className="text-gray-600 mt-1">
          Here's what's happening with your thumbnail tests.
        </p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-primary-100 rounded-lg">
              <FlaskConical className="w-6 h-6 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm text-gray-500">Active Tests</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.active || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm text-gray-500">Completed</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.completed || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <Image className="w-6 h-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm text-gray-500">Total Tests</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.total || 0}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <Zap className="w-6 h-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm text-gray-500">Credits</p>
              <p className="text-2xl font-bold">{user?.credits_remaining}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          to="/editor"
          className="card hover:border-primary-500 transition-colors group"
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-gray-900">Create Thumbnail</h3>
              <p className="text-sm text-gray-500 mt-1">
                Design and optimize a new thumbnail
              </p>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-primary-600" />
          </div>
        </Link>

        <Link
          to="/tests"
          className="card hover:border-primary-500 transition-colors group"
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-gray-900">New A/B Test</h3>
              <p className="text-sm text-gray-500 mt-1">
                Start testing thumbnail variants
              </p>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-primary-600" />
          </div>
        </Link>

        <Link
          to="/titles"
          className="card hover:border-primary-500 transition-colors group"
        >
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-semibold text-gray-900">Generate Titles</h3>
              <p className="text-sm text-gray-500 mt-1">
                AI-powered title suggestions
              </p>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-primary-600" />
          </div>
        </Link>
      </div>

      {/* Recent Tests */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Recent Tests</h2>
          <Link
            to="/tests"
            className="text-sm text-primary-600 hover:underline"
          >
            View all
          </Link>
        </div>

        {recentTests?.length > 0 ? (
          <div className="space-y-3">
            {recentTests.map((test) => (
              <div
                key={test.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div>
                  <p className="font-medium text-gray-900">{test.name}</p>
                  <p className="text-sm text-gray-500">
                    {test.variants?.length || 0} variants
                  </p>
                </div>
                <span
                  className={`px-2 py-1 text-xs rounded-full ${
                    test.status === 'active'
                      ? 'bg-green-100 text-green-700'
                      : test.status === 'completed'
                      ? 'bg-blue-100 text-blue-700'
                      : 'bg-gray-100 text-gray-700'
                  }`}
                >
                  {test.status}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-gray-500 mb-4">No tests yet</p>
            <Link to="/tests" className="btn btn-primary inline-flex items-center">
              <Plus className="w-4 h-4 mr-2" />
              Create your first test
            </Link>
          </div>
        )}
      </div>
    </div>
  )
}
