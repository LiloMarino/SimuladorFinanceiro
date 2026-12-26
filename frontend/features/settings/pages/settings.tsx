import { InviteBanner } from "@/shared/components/invite-banner";
import { useAuth } from "@/shared/hooks/useAuth";
import { useCan } from "@/shared/hooks/useCan";
import { AppFoldersCard } from "../components/app-folders-card";
import { DangerZoneCard } from "../components/danger-zone-card";
import { JournalSettingsCard } from "../components/journal-settings-card";
import { MatchCard } from "../components/match-card";
import { NewsPositionCard } from "../components/news-position-card";
import { NotificationsCard } from "../components/notifications-card";
import { ProfileCard } from "../components/profile-card";
import { TutorialStyleCard } from "../components/tutorial-style-card";

export default function SettingsPage() {
  const { user } = useAuth();
  const canOpenTunnel = useCan("OPEN_TUNNEL");
  const canRunMatch = useCan("RUN_MATCH");
  const canSeeFolders = useCan("APP_FOLDERS");
  if (!user) return null;

  return (
    <div className="grid items-start gap-5 grid-cols-2">
      {/* Convite da sala */}
      {canOpenTunnel && (
        <div className="col-span-2">
          <InviteBanner />
        </div>
      )}
      <div className="grid gap-5">
        <JournalSettingsCard />
        {canRunMatch && <MatchCard />}
        {canSeeFolders && <AppFoldersCard />}
      </div>
      <div className="grid gap-5">
        <ProfileCard nickname={user.nickname} />
        <NewsPositionCard />
        <TutorialStyleCard />
        <NotificationsCard />
      </div>
      {/* Zona de perigo */}
      <div className="col-span-2">
        <DangerZoneCard nickname={user.nickname} />
      </div>
    </div>
  );
}
