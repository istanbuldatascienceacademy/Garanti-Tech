"""Copilot kullanım maliyeti — fiyat tablosu ve hesap motoru.

Fiyatlar GitHub Docs · Models and pricing sayfasından alındı.
Doğrulama tarihi: 24 Kasım 2026.

Fiyatlar değişiyor. Kendi kurumunuz için hesap yapmadan önce tabloyu
güncel sayfayla karşılaştırın:
  docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing
"""

from __future__ import annotations

from dataclasses import dataclass, field

RATE_SOURCE = "GitHub Docs · Models and pricing · 24 Kasım 2026"
CREDIT_USD = 0.01  # 1 AI kredisi = 1 sent


@dataclass(frozen=True)
class ModelRate:
    """Bir modelin 1M token başına fiyatları (USD).

    category: hafif / dengeli / güçlü — yönlendirme tablosu için sınıf.
    long_context_threshold: bu girdi token sayısı aşılınca uzun bağlam
      fiyatlarına geçilir. Eşik modele göre değişiyor: 100K, 200K veya 272K.
    """

    name: str
    vendor: str
    category: str
    input_: float
    cached_input: float
    output: float
    cache_write: float | None = None
    long_context_threshold: int | None = None
    long_input: float | None = None
    long_cached_input: float | None = None
    long_output: float | None = None
    long_cache_write: float | None = None

    def rates_for(self, input_tokens: int) -> tuple[float, float, float, float | None]:
        """(girdi, önbellekli girdi, çıktı, önbelleğe yazma) — kademeye göre."""
        asiyor = (
            self.long_context_threshold is not None
            and input_tokens > self.long_context_threshold
            and self.long_input is not None
        )
        if not asiyor:
            return self.input_, self.cached_input, self.output, self.cache_write
        return (
            self.long_input,
            self.long_cached_input if self.long_cached_input is not None else self.cached_input,
            self.long_output if self.long_output is not None else self.output,
            self.long_cache_write if self.long_cache_write is not None else self.cache_write,
        )


# ---------------------------------------------------------------------------
# Fiyat tablosu · 24 Kasım 2026
# ---------------------------------------------------------------------------
# Atölyede kullanılan alt küme. Tam liste GitHub Docs'ta; buraya eğitimin
# ihtiyaç duyduğu uçlar ve orta sınıf alındı.

RATES: dict[str, ModelRate] = {
    # --- en hafif uç -------------------------------------------------------
    "gpt-6-luna": ModelRate(
        "GPT-6 Luna", "OpenAI", "hafif",
        input_=0.10, cached_input=0.01, output=0.50, cache_write=0.125,
        long_context_threshold=272_000,
        long_input=0.20, long_cached_input=0.02, long_output=0.75,
        long_cache_write=0.25,
    ),
    "claude-haiku-5.5": ModelRate(
        "Claude Haiku 5.5", "Anthropic", "hafif",
        input_=0.10, cached_input=0.01, output=0.50, cache_write=0.125,
        # Dikkat: eşik 100K ve sıçrama 5 kat — tablodaki en sert kırılma.
        long_context_threshold=100_000,
        long_input=0.50, long_cached_input=0.05, long_output=2.50,
        long_cache_write=0.625,
    ),
    "gpt-5.6-luna": ModelRate(
        "GPT-5.6 Luna", "OpenAI", "hafif",
        input_=0.20, cached_input=0.02, output=1.20, cache_write=0.25,
        long_context_threshold=200_000,
        long_input=0.40, long_cached_input=0.04, long_output=1.80,
        long_cache_write=0.50,
    ),
    # --- dengeli orta ------------------------------------------------------
    "gpt-6-sol": ModelRate(
        "GPT-6 Sol", "OpenAI", "dengeli",
        input_=2.00, cached_input=0.20, output=10.00, cache_write=2.50,
        long_context_threshold=272_000,
        long_input=4.00, long_cached_input=0.40, long_output=15.00,
        long_cache_write=5.00,
    ),
    "gpt-6.1-sol": ModelRate(
        "GPT-6.1 Sol", "OpenAI", "dengeli",
        # Önbellek burada 20 kat ucuz — tablodaki en iyi önbellek oranı.
        input_=2.00, cached_input=0.10, output=10.00, cache_write=2.50,
        long_context_threshold=272_000,
        long_input=4.00, long_cached_input=0.20, long_output=15.00,
        long_cache_write=5.00,
    ),
    "gpt-5.6-terra": ModelRate(
        "GPT-5.6 Terra", "OpenAI", "dengeli",
        input_=2.00, cached_input=0.20, output=12.00, cache_write=2.50,
        long_context_threshold=272_000,
        long_input=4.00, long_cached_input=0.40, long_output=18.00,
        long_cache_write=5.00,
    ),
    "claude-sonnet-5.5": ModelRate(
        "Claude Sonnet 5.5", "Anthropic", "dengeli",
        input_=2.00, cached_input=0.10, output=10.00, cache_write=2.50,
    ),
    "gemini-4-argon": ModelRate(
        "Gemini 4 Argon", "Google", "dengeli",
        input_=2.00, cached_input=0.10, output=10.00,
    ),
    # --- güçlü uç ----------------------------------------------------------
    "gpt-5.6-sol": ModelRate(
        "GPT-5.6 Sol", "OpenAI", "güçlü",
        input_=4.00, cached_input=0.40, output=20.00, cache_write=5.00,
        long_context_threshold=272_000,
        long_input=8.00, long_cached_input=0.80, long_output=30.00,
        long_cache_write=10.00,
    ),
    "claude-opus-5.5": ModelRate(
        "Claude Opus 5.5", "Anthropic", "güçlü",
        input_=4.00, cached_input=0.20, output=20.00, cache_write=5.00,
    ),
    "gpt-6-astra": ModelRate(
        "GPT-6 Astra", "OpenAI", "güçlü",
        input_=10.00, cached_input=1.00, output=50.00, cache_write=12.50,
        long_context_threshold=272_000,
        long_input=20.00, long_cached_input=2.00, long_output=75.00,
        long_cache_write=25.00,
    ),
}


@dataclass
class Interaction:
    """Tek bir model API çağrısı.

    Agent modunda bir koşu onlarca Interaction demektir — her tur ayrı
    çağrı, her çağrı ayrı ölçülüyor.
    """

    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0
    cache_write_tokens: int = 0
    label: str = ""

    def __post_init__(self) -> None:
        if self.model not in RATES:
            raise ValueError(
                f"Bilinmeyen model '{self.model}'. "
                f"Seçenekler: {', '.join(sorted(RATES))}"
            )
        for alan in ("input_tokens", "output_tokens",
                     "cached_input_tokens", "cache_write_tokens"):
            if getattr(self, alan) < 0:
                raise ValueError(f"{alan} negatif olamaz.")

    @property
    def total_input(self) -> int:
        """Eşik karşılaştırması için gönderilen toplam girdi."""
        return self.input_tokens + self.cached_input_tokens

    @property
    def rate(self) -> ModelRate:
        return RATES[self.model]

    def cost_usd(self) -> float:
        g, og, c, oy = self.rate.rates_for(self.total_input)
        bedel = (
            self.input_tokens * g
            + self.cached_input_tokens * og
            + self.output_tokens * c
        ) / 1_000_000
        if self.cache_write_tokens and oy is not None:
            bedel += self.cache_write_tokens * oy / 1_000_000
        return bedel

    def credits(self) -> float:
        return self.cost_usd() / CREDIT_USD

    def is_long_context(self) -> bool:
        esik = self.rate.long_context_threshold
        return esik is not None and self.total_input > esik

    def breakdown(self) -> dict:
        g, og, c, oy = self.rate.rates_for(self.total_input)
        return {
            "label": self.label or self.rate.name,
            "model": self.rate.name,
            "input_tokens": self.input_tokens,
            "cached_input_tokens": self.cached_input_tokens,
            "output_tokens": self.output_tokens,
            "cache_write_tokens": self.cache_write_tokens,
            "rate_input": g,
            "rate_cached_input": og,
            "rate_output": c,
            "rate_cache_write": oy,
            "long_context": self.is_long_context(),
            "long_context_threshold": self.rate.long_context_threshold,
            "cost_usd": round(self.cost_usd(), 6),
            "credits": round(self.credits(), 2),
        }


# ---------------------------------------------------------------------------
# Ekip ölçeği
# ---------------------------------------------------------------------------
# Dahil kredi artık kredi cinsinden ifade ediliyor: Business 1.900,
# Enterprise 3.900 kredi/koltuk/ay. Dolar karşılığı aynı ($19 / $39) ama
# GitHub'ın kullandığı birim kredi, biz de onu kullanıyoruz.

BUSINESS_CREDITS = 1_900
ENTERPRISE_CREDITS = 3_900


@dataclass
class TeamProfile:
    """Bir ekibin aylık kullanımı ve havuzla karşılaştırması."""

    name: str
    seats: int
    interactions_per_dev_per_day: list[Interaction] = field(default_factory=list)
    workdays_per_month: int = 21
    plan_credits_per_seat: int = BUSINESS_CREDITS

    def daily_cost_per_dev(self) -> float:
        return sum(i.cost_usd() for i in self.interactions_per_dev_per_day)

    def monthly_cost(self) -> float:
        return self.daily_cost_per_dev() * self.workdays_per_month * self.seats

    def monthly_allowance_usd(self) -> float:
        """Havuz fatura varlığı düzeyinde toplanıyor, koltuk başına değil."""
        return self.seats * self.plan_credits_per_seat * CREDIT_USD

    def overage(self) -> float:
        return max(0.0, self.monthly_cost() - self.monthly_allowance_usd())

    def allowance_used_pct(self) -> float:
        havuz = self.monthly_allowance_usd()
        return (self.monthly_cost() / havuz * 100) if havuz else float("inf")

    def summary(self) -> dict:
        return {
            "name": self.name,
            "seats": self.seats,
            "daily_per_dev_usd": round(self.daily_cost_per_dev(), 4),
            "monthly_usd": round(self.monthly_cost(), 2),
            "monthly_credits": round(self.monthly_cost() / CREDIT_USD),
            "allowance_usd": round(self.monthly_allowance_usd(), 2),
            "allowance_credits": self.seats * self.plan_credits_per_seat,
            "allowance_used_pct": round(self.allowance_used_pct(), 1),
            "overage_usd": round(self.overage(), 2),
        }


def compare(before: TeamProfile, after: TeamProfile) -> dict:
    o, s = before.monthly_cost(), after.monthly_cost()
    return {
        "before_usd": round(o, 2),
        "after_usd": round(s, 2),
        "saving_usd": round(o - s, 2),
        "saving_pct": round((o - s) / o * 100, 1) if o else 0.0,
        "annual_saving_usd": round((o - s) * 12, 2),
    }


def estimate_tokens(text: str) -> int:
    """Kaba token tahmini: ~3 karakter = 1 token.

    Gerçek tokenizer değil. Talimat dosyalarını tartmak için yeterli,
    fatura hesabı için değil — gerçek rakam AI usage raporunda.
    """
    return max(1, len(text) // 3)


# ---------------------------------------------------------------------------
# Agent modu
# ---------------------------------------------------------------------------
# Agent modu tek bir istek değil, bir döngü: model araç çağırıyor, araç
# dönüyor, model sonucu okuyup yeniden karar veriyor. Her geçiş ayrı bir API
# çağrısı ve her biri ayrı ölçülüyor.
#
# Pahalı kısım: API'nin hafızası yok, her geçiş bağlamın tamamını yeniden
# gönderiyor. Girdi tur sayısıyla doğrusal değil, KARESEL büyüyor:
#
#     toplam girdi = tur × taban + artış × tur × (tur − 1) / 2
#
# Kasım 2026 eki: JetBrains'te /compact komutu oturum bağlamını sıkıştırıyor.
# Bu, karesel terimi ortadan kaldırmıyor ama sayacı geri alıyor — aşağıdaki
# compact_every parametresi onu modelliyor.


@dataclass
class AgentRun:
    """Çok turlu bir agent koşusu, tur tur modellenmiş.

    base_tokens         her turda yeniden gönderilen bağlam: talimat
                        dosyaları, açık dosyalar, araç şemaları
    tool_schema_tokens  base_tokens'ın araç şeması olan kısmı
    turns               koşudaki LLM çağrısı sayısı
    growth_per_turn     her geçişin geçmişe eklediği (araç çağrısı + sonucu)
    output_per_turn     modelin her geçişte yazdığı
    cached              sabit önek ilk turdan sonra önbellekten mi okunuyor
    compact_every       kaç turda bir /compact ile geçmiş sıfırlanıyor
                        (0 = hiç; JetBrains'te komut mevcut)
    """

    model: str
    base_tokens: int
    turns: int
    growth_per_turn: int
    output_per_turn: int
    tool_schema_tokens: int = 0
    cached: bool = False
    compact_every: int = 0
    label: str = ""

    def __post_init__(self) -> None:
        if self.model not in RATES:
            raise ValueError(f"Bilinmeyen model '{self.model}'.")
        if self.turns < 1:
            raise ValueError("Bir agent koşusu en az bir tur sürer.")
        if self.tool_schema_tokens > self.base_tokens:
            raise ValueError("Araç şemaları taban bağlamdan büyük olamaz.")
        if self.compact_every < 0:
            raise ValueError("compact_every negatif olamaz.")
        for alan in ("base_tokens", "growth_per_turn", "output_per_turn",
                     "tool_schema_tokens"):
            if getattr(self, alan) < 0:
                raise ValueError(f"{alan} negatif olamaz.")

    def _history_at(self, tur_index: int) -> int:
        """tur_index (0'dan) başındaki geçmiş token sayısı."""
        if self.compact_every:
            # /compact geçmişi sıfırlıyor; sayaç son sıkıştırmadan beri.
            gecen = tur_index % self.compact_every
            return self.growth_per_turn * gecen
        return self.growth_per_turn * tur_index

    def interactions(self) -> list[Interaction]:
        """Her tur için bir Interaction — her geçiş kendi fiyatıyla."""
        cikti: list[Interaction] = []
        oran = RATES[self.model]
        for i in range(self.turns):
            gecmis = self._history_at(i)
            if not self.cached:
                cikti.append(Interaction(
                    self.model,
                    input_tokens=self.base_tokens + gecmis,
                    output_tokens=self.output_per_turn,
                    label=f"tur {i + 1}",
                ))
                continue
            if i == 0:
                cikti.append(Interaction(
                    self.model,
                    input_tokens=self.base_tokens,
                    output_tokens=self.output_per_turn,
                    cache_write_tokens=(
                        self.base_tokens if oran.cache_write is not None else 0
                    ),
                    label="tur 1 (önbelleğe yazıldı)",
                ))
            else:
                cikti.append(Interaction(
                    self.model,
                    input_tokens=gecmis,
                    cached_input_tokens=self.base_tokens,
                    output_tokens=self.output_per_turn,
                    label=f"tur {i + 1} (önbellekten)",
                ))
        return cikti

    def total_input_tokens(self) -> int:
        return sum(t.total_input for t in self.interactions())

    def total_output_tokens(self) -> int:
        return self.output_per_turn * self.turns

    def cost_usd(self) -> float:
        return sum(t.cost_usd() for t in self.interactions())

    def credits(self) -> float:
        return self.cost_usd() / CREDIT_USD

    def schema_tax_tokens(self) -> int:
        """Koşu boyunca yeniden gönderilen araç şeması toplamı."""
        return self.tool_schema_tokens * self.turns

    def long_context_turns(self) -> int:
        """Kaç tur uzun bağlam fiyatına girdi."""
        return sum(1 for t in self.interactions() if t.is_long_context())

    def summary(self) -> dict:
        return {
            "label": self.label or f"{self.turns} turlu agent koşusu",
            "model": RATES[self.model].name,
            "turns": self.turns,
            "input_tokens": self.total_input_tokens(),
            "output_tokens": self.total_output_tokens(),
            "schema_tax_tokens": self.schema_tax_tokens(),
            "long_context_turns": self.long_context_turns(),
            "cost_usd": round(self.cost_usd(), 4),
            "credits": round(self.credits(), 1),
            "cached": self.cached,
            "compact_every": self.compact_every,
        }


def chat_equivalent(run: AgentRun) -> Interaction:
    """Agent koşusunun karşılaştırıldığı tek sohbet turu."""
    return Interaction(
        run.model,
        input_tokens=run.base_tokens,
        output_tokens=run.output_per_turn,
        label="tek sohbet turu",
    )
