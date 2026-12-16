// Typed API client + domain models — Hisham Ramadan
// The shape of code behind dashboards and storefronts I ship.

export interface Campaign {
  id: string;
  name: string;
  status: "active" | "paused" | "ended";
  spendEGP: number;
  conversations: number;
  startedAt: string; // ISO date
}

export interface CampaignStats extends Campaign {
  costPerConversation: number | null;
  verdict: "scale" | "watch" | "pause";
}

/** Judge a campaign by cost per conversation (EGP thresholds). */
export function judge(c: Campaign): CampaignStats {
  const cpc = c.conversations > 0 ? c.spendEGP / c.conversations : null;
  const verdict: CampaignStats["verdict"] =
    cpc === null ? "watch" : cpc < 16 ? "scale" : cpc > 22 ? "pause" : "watch";
  return { ...c, costPerConversation: cpc, verdict };
}

export class ApiClient {
  constructor(private baseUrl: string, private token?: string) {}

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
        ...init.headers,
      },
    });
    if (!res.ok) {
      const body = await res.text().catch(() => "");
      throw new Error(`API ${res.status} on ${path}: ${body.slice(0, 200)}`);
    }
    return (await res.json()) as T;
  }

  get<T>(path: string): Promise<T> {
    return this.request<T>(path);
  }

  post<T>(path: string, data: unknown): Promise<T> {
    return this.request<T>(path, { method: "POST", body: JSON.stringify(data) });
  }

  async campaigns(): Promise<CampaignStats[]> {
    const rows = await this.get<Campaign[]>("/campaigns");
    return rows.map(judge).sort((a, b) =>
      (a.costPerConversation ?? Infinity) - (b.costPerConversation ?? Infinity)
    );
  }
}

/** Group items by a key, preserving insertion order. */
export function groupBy<T, K extends string | number>(
  items: readonly T[],
  key: (item: T) => K
): Map<K, T[]> {
  const out = new Map<K, T[]>();
  for (const item of items) {
    const k = key(item);
    const bucket = out.get(k);
    if (bucket) bucket.push(item);
    else out.set(k, [item]);
  }
  return out;
}

/** Slugify Arabic or English titles for URLs (keeps Arabic letters). */
export function slugify(title: string): string {
  return title
    .trim()
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, "-")
    .replace(/^-+|-+$/g, "");
}

export interface Book {
  title: string;
  pages: number;
  language: "ar" | "en";
  free: true;
  license: "CC BY 4.0";
}

export const libraryStats = (books: Book[]) => ({
  count: books.length,
  totalPages: books.reduce((sum, b) => sum + b.pages, 0),
  arabic: books.filter((b) => b.language === "ar").length,
  english: books.filter((b) => b.language === "en").length,
});
