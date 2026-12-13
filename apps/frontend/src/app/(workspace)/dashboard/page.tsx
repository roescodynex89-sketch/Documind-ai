import { StatsGrid } from "@/components/dashboard/stats-grid";
import { RecentDocuments } from "@/components/dashboard/recent-documents";
import { QuickUploadCard } from "@/components/dashboard/quick-upload-card";
import { SuggestedQuestionsCard } from "@/components/dashboard/suggested-questions-card";
import { ActivityList } from "@/components/dashboard/activity-list";
import { ChatCtaCard } from "@/components/dashboard/chat-cta-card";

export const metadata = { title: "Overview" };

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold tracking-tight">
          Workspace overview
        </h2>
        <p className="text-muted mt-1 text-sm">
          Live snapshot of your document knowledge space.
        </p>
      </div>

      <StatsGrid />

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <RecentDocuments />
        </div>
        <div className="space-y-4">
          <QuickUploadCard />
          <ChatCtaCard />
          <div>
            <h3 className="mb-2 px-1 text-xs font-semibold uppercase tracking-wider text-muted">
              Recent activity
            </h3>
            <ActivityList />
          </div>
        </div>
      </div>

      <SuggestedQuestionsCard />
    </div>
  );
}