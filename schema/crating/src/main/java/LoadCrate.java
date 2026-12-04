import edu.kit.datamanager.ro_crate.Crate;
import edu.kit.datamanager.ro_crate.RoCrate;
import edu.kit.datamanager.ro_crate.entities.data.DataEntity;
import edu.kit.datamanager.ro_crate.reader.Readers;

import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Load probe for EDO round-trip RO-Crates against kit-data-manager
 * {@code ro-crate-java} — the library novacrate embeds.
 *
 * Usage: mvn -q compile exec:java -Dexec.args="&lt;path-to-crate-folder&gt;"
 *
 * Exit code 0 = the crate parses (novacrate's loader should too);
 * any parse failure propagates as an exception with a loud message.
 */
public class LoadCrate {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println("usage: LoadCrate <path-to-crate-folder>");
            System.exit(2);
        }
        Path crateDir = Path.of(args[0]).toAbsolutePath();
        System.out.println("crate dir exists: " + Files.isDirectory(crateDir) + " -> " + crateDir);
        if (!Files.isRegularFile(crateDir.resolve("ro-crate-metadata.json"))) {
            System.err.println("no ro-crate-metadata.json in " + crateDir);
            System.exit(2);
        }
        Crate crate = Readers.newFolderReader().readCrate(crateDir.toString());
        System.out.println("loaded OK");
        if (crate instanceof RoCrate roCrate) {
            var root = roCrate.getRootDataEntity();
            System.out.println("root: " + root.getId()
                    + " props=" + root.getProperties());
            System.out.println("data entities: " + roCrate.getAllDataEntities().size());
            for (DataEntity e : roCrate.getAllDataEntities()) {
                System.out.println("  " + e.getId() + " " + e.getProperties().get("@type"));
            }
            System.out.println("contextual entities: "
                    + roCrate.getAllContextualEntities().size());
        }
    }
}
