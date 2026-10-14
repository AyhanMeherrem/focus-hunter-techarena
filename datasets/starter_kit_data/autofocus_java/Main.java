import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;

public class Main {
    private static final byte[] MEMORY_LIMIT =
        "ERROR MEMORY_LIMIT\n".getBytes(java.nio.charset.StandardCharsets.US_ASCII);
    private static final BufferedReader INPUT =
        new BufferedReader(new InputStreamReader(System.in));

    public static int runMotor(int index) {
        System.out.println(index);
        System.out.flush();
        try {
            return Integer.parseInt(INPUT.readLine());
        } catch (IOException | NumberFormatException error) {
            System.exit(1);
            return -1;
        }
    }

    public static void main(String[] args) throws IOException {
        int arrayLength = Integer.parseInt(INPUT.readLine());
        // Initialize the output path before contestant allocations exhaust the heap.
        System.out.write(MEMORY_LIMIT, 0, 0);
        System.out.flush();
        try {
            if (Solution.findPeak(arrayLength) != 0) {
                System.err.println("The contestant function must return integer 0 on success. Move the motor to your chosen position before returning; do not return the position itself.");
                System.out.println("ERROR INVALID_RETURN");
                System.out.flush();
                System.exit(1);
            }
        } catch (OutOfMemoryError error) {
            System.out.write(MEMORY_LIMIT, 0, MEMORY_LIMIT.length);
            System.out.flush();
            error.printStackTrace();
            System.exit(1);
        }
        System.out.println("DONE");
        System.out.flush();
    }
}
