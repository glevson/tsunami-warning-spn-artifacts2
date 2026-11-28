import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.Arrays;
import org.modcs.tools.api.*;
public final class EvaluateScript {
  public static void main(String[] a) throws Exception {
    String s = new String(Files.readAllBytes(Paths.get(a[0])), StandardCharsets.UTF_8);
    EvaluationRequest r = EvaluationRequest.builder(s).model(a[1]).metrics(Arrays.copyOfRange(a,2,a.length)).timeoutSeconds(170).maxHeapMegabytes(2048).build();
    EvaluationResult res = MercuryEvaluator.evaluate(r);
    System.out.println(res.toText());
  }
}
