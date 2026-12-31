import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface PlaceholderScreenProps {
  title: string;
  phase: string;
  description: string;
}

export function PlaceholderScreen({ title, phase, description }: PlaceholderScreenProps) {
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
          <p className="mt-1 text-sm text-secondary-foreground">{description}</p>
        </div>
        <Badge variant="accent">Scheduled {phase}</Badge>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Screen scaffolded in Phase 1 Command Centre</CardTitle>
          <CardDescription>
            This route is registered in the 13-screen information architecture and will be
            activated during {phase} of the Development Journey.
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-3">
          <Button asChild>
            <Link href="/projects">Open Projects</Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/providers">Inspect Model Providers</Link>
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
