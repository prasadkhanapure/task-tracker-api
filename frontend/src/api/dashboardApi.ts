import type { DashboardStats, RecurrenceAnalytics } from "../types/dashboard";
import { baseApi } from "./baseApi";

export const DashboardApi = baseApi.injectEndpoints({
  endpoints: (builder) => ({
    getDashboardStats: builder.query<DashboardStats, void>({
      query: () => ({
        url: "dashboard/stats/",
      }),
      providesTags: ["Projects", "Tasks"],
    }),

    getReccurrenceAnalytics: builder.query<RecurrenceAnalytics[], void>({
      query: () => ({
        url: "recurrence-rules/analytics",
      }),
      providesTags: ["RecurrenceAnalytics"],
    }),
  }),
});

export const { useGetDashboardStatsQuery, useGetReccurrenceAnalyticsQuery } = DashboardApi;
