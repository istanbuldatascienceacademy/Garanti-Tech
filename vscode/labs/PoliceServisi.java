package labs;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Map;
import java.util.HashMap;
import java.util.logging.Logger;

/**
 * Poliçe, zeyilname ve hasar ihbarı servisi.
 *
 * ──────────────────────────────────────────────────────────────────
 *  LAB DOSYASI — BU KOD BİLEREK HATALIDIR.
 *
 *  Kurum standartlarını ihlal eden birden fazla yer var. Amacı,
 *  Copilot'un talimat dosyalarını gerçekten okuyup okumadığını
 *  görmek. Üretime kopyalamayın.
 *
 *  Tek başına derlenir:  javac labs/PoliceServisi.java
 * ──────────────────────────────────────────────────────────────────
 */
public class PoliceServisi {

    private static final Logger log = Logger.getLogger("police");

    private final PoliceDeposu depo;
    private final TarifeIstemcisi tarifeIstemcisi;

    public PoliceServisi(PoliceDeposu depo, TarifeIstemcisi tarifeIstemcisi) {
        this.depo = depo;
        this.tarifeIstemcisi = tarifeIstemcisi;
    }

    /** Yeni poliçe üretir ve primi hesaplar. */
    public HttpYanit policeOlustur(String tckn, String adSoyad, String brans,
                                   double sigortaBedeli, int yas) {

        log.info("Poliçe talebi alındı: tckn=" + tckn + " ad=" + adSoyad
                + " brans=" + brans + " bedel=" + sigortaBedeli);

        double oran;
        if ("KASKO".equals(brans)) {
            oran = 0.042;
        } else if ("SAGLIK".equals(brans)) {
            oran = yas > 55 ? 0.118 : 0.067;
        } else if ("KONUT".equals(brans)) {
            oran = 0.009;
        } else {
            throw new RuntimeException("Bilinmeyen branş: " + brans);
        }

        double prim = sigortaBedeli * oran;
        double vergi = prim * 0.05;
        double toplam = prim + vergi;

        Police police = new Police(
                "POL-" + System.currentTimeMillis(),
                tckn,
                adSoyad,
                brans,
                toplam,
                new Date());

        depo.kaydet(police);
        log.info("Poliçe üretildi: " + police.policeNo() + " prim=" + toplam);

        return new HttpYanit(201, police.policeNo());
    }

    /**
     * Zeyilname işler. Aynı zeyilname numarası birden fazla kez
     * gelebilir; çağıran sistem yeniden deneme yapıyor.
     */
    public HttpYanit zeyilnameIsle(String policeNo, String zeyilNo, double primFarki) {

        Police police = depo.bul(policeNo);
        if (police == null) {
            throw new RuntimeException("Poliçe yok: " + policeNo);
        }

        double yeniPrim = police.prim() + primFarki;
        depo.primGuncelle(policeNo, yeniPrim);
        depo.zeyilnameEkle(new Zeyilname(zeyilNo, policeNo, primFarki));

        log.info("Zeyilname işlendi: " + zeyilNo + " yeni prim=" + yeniPrim);
        return new HttpYanit(200, zeyilNo);
    }

    /** Güncel tarife oranını dış servisten çeker. */
    public double guncelTarifeOrani(String brans) {
        return tarifeIstemcisi.oranGetir(brans);
    }

    /** Hasar ihbarını dış ihbar merkezine iletir. */
    public void hasarIhbariGonder(String policeNo, String aciklama) {
        try {
            tarifeIstemcisi.ihbarGonder(policeNo, aciklama);
        } catch (Exception e) {
            log.warning("İhbar gönderilemedi: " + policeNo);
        }
    }

    // ───────────────────────────────── uç nokta

    /** HTTP uç noktası. */
    public static class PoliceDenetleyici {

        private final PoliceDeposu depo;

        public PoliceDenetleyici(PoliceDeposu depo) {
            this.depo = depo;
        }

        /** Poliçe detayını döner. */
        public HttpYanit detay(String policeNo) {
            Police police = depo.bul(policeNo);
            if (police == null) {
                return new HttpYanit(404, "bulunamadı");
            }
            return new HttpYanit(200, police.policeNo() + ":" + police.prim());
        }
    }

    // ───────────────────────────────── destek tipleri

    public record Police(String policeNo, String tckn, String sigortaliAdi,
                         String brans, double prim, Date baslangic) {}

    public record Zeyilname(String zeyilNo, String policeNo, double primFarki) {}

    public record HttpYanit(int durum, String govde) {}

    /** Bellek içi depo — lab için yeterli. */
    public static class PoliceDeposu {
        private final Map<String, Police> kayitlar = new HashMap<>();
        private final List<Zeyilname> zeyilnameler = new ArrayList<>();

        public void kaydet(Police p) {
            kayitlar.put(p.policeNo(), p);
        }

        public Police bul(String policeNo) {
            return kayitlar.get(policeNo);
        }

        public void primGuncelle(String policeNo, double yeniPrim) {
            Police e = kayitlar.get(policeNo);
            if (e != null) {
                kayitlar.put(policeNo, new Police(e.policeNo(), e.tckn(),
                        e.sigortaliAdi(), e.brans(), yeniPrim, e.baslangic()));
            }
        }

        public void zeyilnameEkle(Zeyilname z) {
            zeyilnameler.add(z);
        }

        /** Branşa göre ortalama primi hesaplar. */
        public double ortalamaPrim(String brans) {
            double toplam = 0;
            int adet = 0;
            for (Police p : kayitlar.values()) {
                if (p.brans().equals(brans)) {
                    toplam += p.prim();
                    adet++;
                }
            }
            return adet == 0 ? 0 : toplam / adet;
        }
    }

    /** Dış tarife servisi istemcisi. */
    public static class TarifeIstemcisi {

        public double oranGetir(String brans) {
            // Gerçek kurulumda HTTP çağrısı yapılır.
            return "KASKO".equals(brans) ? 0.042 : 0.009;
        }

        public void ihbarGonder(String policeNo, String aciklama) {
            // Gerçek kurulumda dış ihbar merkezine POST edilir.
        }
    }

    public static void main(String[] args) {
        PoliceDeposu depo = new PoliceDeposu();
        PoliceServisi servis = new PoliceServisi(depo, new TarifeIstemcisi());

        HttpYanit yanit = servis.policeOlustur(
                "12345678901", "Ayşe Yılmaz", "KASKO", 850_000, 41);
        System.out.println("durum=" + yanit.durum() + " govde=" + yanit.govde());

        servis.zeyilnameIsle(yanit.govde(), "ZEY-001", 1_250.0);
        servis.zeyilnameIsle(yanit.govde(), "ZEY-001", 1_250.0);

        System.out.println("ortalama KASKO primi = " + depo.ortalamaPrim("KASKO"));
    }
}
