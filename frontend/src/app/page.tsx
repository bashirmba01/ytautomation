type Channel = {
  id: number;
  name: string;
  niche: string;
  shorts_per_day: number;
  target_duration: number;
  script_tone: string;
  visual_style: string;
  voice_style: string;
  language: string;
  voice_id: string;
  content_group: string;
  is_active: boolean;
};

type ProviderKeyStatus = {
  id: number;
  provider: string;
  capability: string;
  label: string;
  priority: number;
  is_active: boolean;
  requests_today: number;
  cooldown_until: string | null;
  last_error: string | null;
  has_key: boolean;
};

const API = "http://127.0.0.1:8000";

async function getChannels(): Promise<Channel[]> {
  try {
    const response = await fetch(`${API}/channels`, { cache: "no-store" });
    if (!response.ok) return [];
    return response.json();
  } catch {
    return [];
  }
}

async function getProviderKeys(): Promise<ProviderKeyStatus[]> {
  try {
    const response = await fetch(`${API}/providers/keys`, {
      cache: "no-store",
    });
    if (!response.ok) return [];
    return response.json();
  } catch {
    return [];
  }
}

function keyStatus(key: ProviderKeyStatus): {
  label: string;
  className: string;
} {
  if (!key.is_active) {
    return { label: "DISABLED", className: "text-red-400" };
  }
  if (key.cooldown_until && new Date(key.cooldown_until) > new Date()) {
    return { label: "COOLDOWN", className: "text-amber-400" };
  }
  return { label: "READY", className: "text-green-400" };
}

const CAPABILITY_LABELS: Record<string, string> = {
  tts: "Voice (TTS)",
  llm: "LLM (scripts)",
  image: "Images",
  video: "Video",
};

export default async function Home() {
  const channels = await getChannels();
  const providerKeys = await getProviderKeys();

  const dailyTarget = channels.reduce(
    (total, channel) => total + channel.shorts_per_day,
    0
  );

  const capabilities = [...new Set(providerKeys.map((k) => k.capability))];

  return (
    <main className="min-h-screen bg-zinc-950 text-white p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-10">
          <p className="text-zinc-400 text-sm">AI CONTENT PRODUCTION SYSTEM</p>
          <h1 className="text-4xl font-bold mt-2">Shorts OS</h1>
          <p className="text-zinc-400 mt-3">
            YouTube Shorts Automation Control Center
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-10">
          <MetricCard title="Channels" value={`${channels.length}`} />
          <MetricCard title="Daily Target" value={`${dailyTarget}`} />
          <MetricCard title="Ready for Review" value="0" />
          <MetricCard title="Published Today" value="0" />
        </div>

        <div className="mb-12">
          <h2 className="text-2xl font-semibold mb-5">Channels</h2>

          {channels.length === 0 ? (
            <div className="border border-zinc-800 rounded-xl p-10 text-center">
              <p className="text-zinc-400">No channels configured yet.</p>
            </div>
          ) : (
            <div className="grid md:grid-cols-2 gap-5">
              {channels.map((channel) => (
                <div
                  key={channel.id}
                  className="border border-zinc-800 bg-zinc-900 rounded-xl p-6"
                >
                  <div className="flex justify-between">
                    <h3 className="text-xl font-semibold">{channel.name}</h3>
                    <span
                      className={
                        channel.is_active
                          ? "text-green-400 text-sm"
                          : "text-zinc-500 text-sm"
                      }
                    >
                      {channel.is_active ? "ACTIVE" : "PAUSED"}
                    </span>
                  </div>

                  <p className="text-zinc-400 mt-2">{channel.niche}</p>

                  <div className="mt-6 grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-zinc-500">Shorts / Day</p>
                      <p className="text-lg">{channel.shorts_per_day}</p>
                    </div>
                    <div>
                      <p className="text-zinc-500">Duration</p>
                      <p className="text-lg">{channel.target_duration}s</p>
                    </div>
                    <div>
                      <p className="text-zinc-500">Visual</p>
                      <p>{channel.visual_style}</p>
                    </div>
                    <div>
                      <p className="text-zinc-500">Voice</p>
                      <p>{channel.voice_id}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div>
          <h2 className="text-2xl font-semibold mb-2">Provider Pool</h2>
          <p className="text-zinc-500 text-sm mb-5">
            Automatic failover: when one key hits its quota, the next one is
            tried. Cooldown keys recover automatically.
          </p>

          {providerKeys.length === 0 ? (
            <div className="border border-zinc-800 rounded-xl p-10 text-center">
              <p className="text-zinc-400">
                No provider keys. Add keys to backend/.env and restart.
              </p>
            </div>
          ) : (
            <div className="grid md:grid-cols-2 gap-5">
              {capabilities.map((capability) => (
                <div
                  key={capability}
                  className="border border-zinc-800 bg-zinc-900 rounded-xl p-6"
                >
                  <h3 className="text-lg font-semibold mb-4">
                    {CAPABILITY_LABELS[capability] ?? capability}
                  </h3>
                  <ul className="space-y-2 text-sm">
                    {providerKeys
                      .filter((k) => k.capability === capability)
                      .map((key) => {
                        const status = keyStatus(key);
                        return (
                          <li
                            key={key.id}
                            className="flex items-center justify-between border-b border-zinc-800 pb-2"
                          >
                            <span className="text-zinc-300">
                              {key.label}
                              {!key.has_key && (
                                <span className="text-zinc-600">
                                  {" "}
                                  (local/free)
                                </span>
                              )}
                            </span>
                            <span className="flex items-center gap-4">
                              <span className="text-zinc-500">
                                {key.requests_today} req
                              </span>
                              <span className={status.className}>
                                {status.label}
                              </span>
                            </span>
                          </li>
                        );
                      })}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}

function MetricCard({ title, value }: { title: string; value: string }) {
  return (
    <div className="border border-zinc-800 bg-zinc-900 rounded-xl p-5">
      <p className="text-zinc-500 text-sm">{title}</p>
      <p className="text-3xl font-bold mt-2">{value}</p>
    </div>
  );
}
