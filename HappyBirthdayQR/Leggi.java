// Controllo opzionale con la versione Java di ZXing Core, separato da ZXing-C++.
// Dal progetto, con Java 17 e il JAR di sviluppo nella directory indicata
// javac -encoding UTF-8 -cp ../.work/core-3.5.3.jar -d ../.work Leggi.java
// java -cp "../.work/core-3.5.3.jar;../.work" Leggi
import com.google.zxing.BinaryBitmap;
import com.google.zxing.RGBLuminanceSource;
import com.google.zxing.Result;
import com.google.zxing.client.result.ResultParser;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;

class Leggi {
    public static void main(String[] args) throws Exception {
        String atteso = Files.readString(Path.of("payload.txt"));
        BufferedImage png = ImageIO.read(new File("HappyBirthday.png"));
        for (int passo : new int[]{20, 10, 5, 4, 3, 2}) {
            int n = 189 * passo;
            BufferedImage ridotta = new BufferedImage(n, n, BufferedImage.TYPE_INT_RGB);
            var g = ridotta.createGraphics();
            g.drawImage(png, 0, 0, n, n, null);
            g.dispose();
            int[] rgb = ridotta.getRGB(0,0,n,n,null,0,n);
            var sorgente = new RGBLuminanceSource(n, n, rgb);
            var bitmap = new BinaryBitmap(new HybridBinarizer(sorgente));
            Result letto;
            try {
                letto = new QRCodeReader().decode(bitmap);
            } catch (com.google.zxing.ReaderException ex) {
                System.out.printf("%d px/modulo, %s%n", passo, ex);
                continue;
            }
            var analisi = ResultParser.parseResult(letto);
            if (!atteso.equals(letto.getText()) || !atteso.equals(analisi.getDisplayResult()))
                throw new IllegalStateException("Testo modificato dal lettore");
            System.out.printf("%d px/modulo, %d caratteri esatti, tipo %s%n",
                              passo, atteso.length(), analisi.getType());
        }
    }
}
