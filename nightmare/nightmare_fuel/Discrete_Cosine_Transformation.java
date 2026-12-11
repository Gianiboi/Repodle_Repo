import java.awt.Color;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.GridLayout;
import javax.swing.BorderFactory;
import javax.swing.JComponent;
import javax.swing.JFrame;
import javax.swing.JPanel;

public class Discrete_Cosine_Transformation {

    static int[][] frequency = {
            { 1008, 176, 0, 208, 0, 320, 0, 915 },
            { 0, 0, 0, 0, 0, 0, 0, 0 },
            { 0, 0, 0, 0, 0, 0, 0, 0 },
            { 0, 0, 0, 0, 0, 0, 0, 0 },
            { 0, 0, 0, 0, 0, 0, 0, 0 },
            { 0, 0, 0, 0, 0, 0, 0, 0 },
            { 2, 0, 0, 0, 0, 0, 0, 0 },
            { 0, 0, 0, 0, 0, 0, 0, 0 }
            };

    static int[][] image = new int[8][8];

    private static double C(int p) {
        if (p == 0) {
            return (1.0 / Math.sqrt(2));
        } else {
            return 1.0;
        }
    }

    public static void dct_forward(int[][] image, int[][] freq) {
        for (int v = 0; v < 8; v++) {
            for (int u = 0; u < 8; u++) {
                double sum = 0.0;
                for (int x = 0; x < 8; x++) {
                    for (int y = 0; y < 8; y++) {
                        sum = sum + image[y][x] *
                        Math.cos((2.0 * x + 1.0) * u * Math.PI / 16.0) *
                        Math.cos((2.0 * y + 1.0) * v * Math.PI / 16.0);
                    }
                }
                freq[v][u] = (int) (Math.round((C(u) * C(v) * sum / 4.0)));
            }
        }
    }

    public static void dct_inverse(int[][] freq, int[][] image) {
        for (int i = 0; i <= 7; i++) {
            for (int j = 0; j <= 7; j++) {
                double sum = 0.0;
                for (int u = 0; u <= 7; u++) {
                    for (int v = 0; v <= 7; v++) {
                        sum += C(v)*C(u)*freq[v][u]*Math.cos((2*j+1)*u*Math.PI/16)*Math.cos((2*i+1)*v*Math.PI/16);
                    }
                }
                image[i][j] = (int)Math.round(sum/4);
            }
        }
    }

    public static void main(String[] args) {

        dct_inverse(frequency, image);

        JFrame frame = new JFrame("INCO - Inverse DCT");
        JPanel idctPanel = new JPanel();
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setResizable(false);
        idctPanel.setBorder(BorderFactory.createLineBorder(Color.black, 2));
        idctPanel.setPreferredSize(new Dimension(321, 321));
        frame.add(idctPanel);
        frame.pack();
        frame.setVisible(true);

        int[][] idctColors = new int[8][8];
        copyImageToColors(image, idctColors, 8);

        idctPanel.setLayout(new GridLayout());
        idctPanel.add(new Field(idctColors, 8));
        idctPanel.validate();
    }

    private static void copyImageToColors(int[][] image, int[][] idctColors, int N) {
        for (int x = 0; x < N; x++) {
            for (int y = 0; y < N; y++) {
                if (image[y][x] > 255) {
                    idctColors[y][x] = 255;
                } else if (image[y][x] < 0) {
                    idctColors[y][x] = 0;
                } else {
                    idctColors[y][x] = image[y][x];
                }
            }
        }
    }

    private static class Field extends JComponent {

        int[][] idctColors;
        int N;

        Field(int[][] idctColors, int N) {
            this.idctColors = idctColors;
            this.N = N;
        }

        @Override
        public void paintComponent(Graphics g) {
            super.paintComponent(g);

            for (int col = 0; col < N; col++) {
                for (int row = 0; row < N; row++) {
                    int gray = idctColors[col][row];
                    g.setColor(new Color(gray, gray, gray));
                    g.fillRect(row*40, col*40, 40, 40);
                }

            }
        }
    }
}
