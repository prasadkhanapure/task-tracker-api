import type { RecurrenceAnalytics } from "../../types/dashboard";

interface RecurrenceAnalyticsCardProps {
  analytics: RecurrenceAnalytics;
}

const RecurrenceAnalyticsCard = ({
  analytics,
}: RecurrenceAnalyticsCardProps) => {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-slate-900">
          {analytics.title}
        </h3>

        <span className="rounded-full bg-blue-50 px-3 py-1 text-sm text-blue-600">
          Rank #{analytics.rank}
        </span>
      </div>

      <div className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div>
          <p className="text-sm text-slate-500">Total</p>
          <p className="text-2xl font-semibold text-slate-900">
            {analytics.total_occurrences}
          </p>
        </div>

        <div>
          <p className="text-sm text-slate-500">Completed</p>
          <p className="text-2xl font-semibold text-green-600">
            {analytics.completed_occurrences}
          </p>
        </div>

        <div>
          <p className="text-sm text-slate-500">Pending</p>
          <p className="text-2xl font-semibold text-amber-600">
            {analytics.pending_occurrences}
          </p>
        </div>

        <div>
          <p className="text-sm text-slate-500">Won't do</p>
          <p className="text-2xl font-semibold text-slate-500">
            {analytics.wont_do_occurrences}
          </p>
        </div>
      </div>

      <div className="mt-5">
        <div className="mb-2 flex justify-between text-sm">
          <span className="text-slate-500">Completion rate</span>
          <span className="font-semibold text-green-600">
            {analytics.completion_rate}%
          </span>
        </div>

        <div
          className="h-2 overflow-hidden rounded-full bg-slate-200"
          role="progressbar"
          aria-label="Completion rate"
          aria-valuenow={analytics.completion_rate}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div
            className="h-full rounded-full bg-green-500"
            style={{ width: `${analytics.completion_rate}%` }}
          />
        </div>
      </div>
    </div>
  );
};

export default RecurrenceAnalyticsCard;