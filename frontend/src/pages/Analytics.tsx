import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
} from 'recharts'
import { Calendar, Download, TrendingUp, TrendingDown } from 'lucide-react'
import { analyticsApi } from '../services/api'
import type { DashboardStats } from '../types'

export default function Analytics() {
  const [days, setDays] = useState(30)

  const { data: stats } = useQuery<DashboardStats>({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await analyticsApi.getDashboard()
      return response.data
    },
  })

  const { data: trends } = useQuery({
    queryKey: ['ctr-trends', days],
    queryFn: async () => {
      const response = await analyticsApi.getTrends(days)
      return response.data.trends
    },
  })

  const { data: elementPerformance } = useQuery({
    queryKey: ['element-performance'],
    queryFn: async () => {
      const response = await analyticsApi.getElementPerformance()
      return response.data
    },
  })

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
          <p className="text-gray-500">Track performance and discover insights</p>
        </div>
        <div className="flex items-center gap-3">
          <select
            value={days}
            onChange={(e) => setDays(parseInt(e.target.value))}
            className="input w-auto"
          >
            <option value={7}>Last 7 days</option>
            <option value={30}>Last 30 days</option>
            <option value={90}>Last 90 days</option>
          </select>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <p className="text-sm text-gray-500">Total Impressions</p>
          <p className="text-2xl font-bold text-gray-900">
            {stats?.total_impressions?.toLocaleString() || '0'}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-500">Total Clicks</p>
          <p className="text-2xl font-bold text-gray-900">
            {stats?.total_clicks?.toLocaleString() || '0'}
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-500">Average CTR</p>
          <p className="text-2xl font-bold text-primary-600">
            {stats?.average_ctr || 0}%
          </p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-500">Completed Tests</p>
          <p className="text-2xl font-bold text-gray-900">
            {stats?.completed_tests || 0}
          </p>
        </div>
      </div>

      {/* CTR Trends Chart */}
      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-4">CTR Trends</h2>
        {trends && trends.length > 0 ? (
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="date"
                  tickFormatter={(value) =>
                    new Date(value).toLocaleDateString('en-US', {
                      month: 'short',
                      day: 'numeric',
                    })
                  }
                />
                <YAxis />
                <Tooltip
                  labelFormatter={(value) =>
                    new Date(value).toLocaleDateString('en-US', {
                      month: 'long',
                      day: 'numeric',
                      year: 'numeric',
                    })
                  }
                />
                <Line
                  type="monotone"
                  dataKey="winner_ctr"
                  stroke="#0ea5e9"
                  strokeWidth={2}
                  dot={{ r: 4 }}
                  name="Winner CTR"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="h-80 flex items-center justify-center text-gray-500">
            No trend data available yet
          </div>
        )}
      </div>

      {/* Element Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="font-semibold text-gray-900 mb-4">Face Analysis</h2>
          {elementPerformance?.faces ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">With Face</span>
                <div className="text-right">
                  <p className="font-medium">
                    {elementPerformance.faces.with_face.count} thumbnails
                  </p>
                  <p className="text-sm text-gray-500">
                    Avg CTR: {elementPerformance.faces.with_face.avg_ctr || 'N/A'}%
                  </p>
                </div>
              </div>
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">Without Face</span>
                <div className="text-right">
                  <p className="font-medium">
                    {elementPerformance.faces.without_face.count} thumbnails
                  </p>
                  <p className="text-sm text-gray-500">
                    Avg CTR: {elementPerformance.faces.without_face.avg_ctr || 'N/A'}%
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-gray-500">No data available</p>
          )}
        </div>

        <div className="card">
          <h2 className="font-semibold text-gray-900 mb-4">Text Analysis</h2>
          {elementPerformance?.text ? (
            <div className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">With Text</span>
                <div className="text-right">
                  <p className="font-medium">
                    {elementPerformance.text.with_text.count} thumbnails
                  </p>
                  <p className="text-sm text-gray-500">
                    Avg CTR: {elementPerformance.text.with_text.avg_ctr || 'N/A'}%
                  </p>
                </div>
              </div>
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="text-gray-600">Without Text</span>
                <div className="text-right">
                  <p className="font-medium">
                    {elementPerformance.text.without_text.count} thumbnails
                  </p>
                  <p className="text-sm text-gray-500">
                    Avg CTR: {elementPerformance.text.without_text.avg_ctr || 'N/A'}%
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <p className="text-gray-500">No data available</p>
          )}
        </div>
      </div>

      {/* Insights */}
      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-4">Key Insights</h2>
        <div className="space-y-3">
          <div className="flex items-start gap-3 p-3 bg-green-50 rounded-lg">
            <TrendingUp className="text-green-600 flex-shrink-0 mt-0.5" size={20} />
            <div>
              <p className="font-medium text-gray-900">
                Thumbnails with faces perform better
              </p>
              <p className="text-sm text-gray-600">
                Adding a face to your thumbnail can increase CTR by up to 38%
              </p>
            </div>
          </div>
          <div className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
            <TrendingUp className="text-blue-600 flex-shrink-0 mt-0.5" size={20} />
            <div>
              <p className="font-medium text-gray-900">
                High saturation colors attract attention
              </p>
              <p className="text-sm text-gray-600">
                Vibrant colors in thumbnails correlate with higher click-through rates
              </p>
            </div>
          </div>
          <div className="flex items-start gap-3 p-3 bg-yellow-50 rounded-lg">
            <TrendingDown className="text-yellow-600 flex-shrink-0 mt-0.5" size={20} />
            <div>
              <p className="font-medium text-gray-900">
                Avoid dark thumbnails
              </p>
              <p className="text-sm text-gray-600">
                Thumbnails with low brightness tend to get overlooked in feeds
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
