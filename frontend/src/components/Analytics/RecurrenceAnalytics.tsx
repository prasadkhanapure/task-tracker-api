import { useGetReccurrenceAnalyticsQuery } from "../../api/dashboardApi";
import RecurrenceAnalyticsCard from "./RecurrenceAnalyticsCard";

const RecurrenceAnalytics = () => {
  const {
    data: analyticsData,
    isLoading: isAnalyticsLoading,
    isError: isAnalyticsError,
  } = useGetReccurrenceAnalyticsQuery();

  if (isAnalyticsLoading) return <p>Loading Recurrence Analytics</p>;
  if (isAnalyticsError) return <p>Failed to load Recurrence Analytics</p>;

  if (!analyticsData || analyticsData.length === 0) {
    return <p>Recurrence Analytics unavailable.</p>;
  }

  return (
    <section className="mt-6">
    <h2 className="mb-4 text-xl font-semibold text-slate-900">
      Recurring Task Analytics
    </h2>
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
      {analyticsData.map((stat) => (
        <RecurrenceAnalyticsCard
          key={stat.recurrence_rule_id}
          analytics={stat}
        />
      ))}
    </div>
    </section>
  );
};
export default RecurrenceAnalytics;
