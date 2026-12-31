import { notFound } from "next/navigation";
import { COMMAND_CENTRE_SCREENS } from "@/components/shell/nav-items";
import { PlaceholderScreen } from "@/components/shell/placeholder-screen";

export default async function PlannedSectionPage({
  params,
}: {
  params: Promise<{ section: string }>;
}) {
  const { section } = await params;
  const match = COMMAND_CENTRE_SCREENS.find((item) => item.href === `/${section}`);

  if (!match) {
    notFound();
  }

  return (
    <PlaceholderScreen
      title={match.label}
      phase={match.phase}
      description={match.description}
    />
  );
}
