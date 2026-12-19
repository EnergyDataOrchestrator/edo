package org.edo.transformations.orcid;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Map;
import org.edo.transformations.orcid.OrcidToRegimo.TransformationException;
import org.junit.jupiter.api.Test;

/**
 * Unit tests for the generated ORCID -> regimo transformation on the shared
 * resolver fixtures (testing/sockets/orcid/).
 */
class OrcidToRegimoTest {

    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final String ORCID_ID = "0000-0002-1825-0097";

    @SuppressWarnings("unchecked")
    private static Map<String, Object> fixture(String name) throws IOException {
        Path current = Path.of(System.getProperty("user.dir")).toAbsolutePath();
        for (Path candidate = current; candidate != null;
                candidate = candidate.getParent()) {
            Path fixture = candidate.resolve("testing").resolve("sockets")
                .resolve("orcid").resolve(name);
            if (Files.isRegularFile(fixture)) {
                return MAPPER.readValue(fixture.toFile(), LinkedHashMap.class);
            }
        }
        throw new IOException("fixture not found: " + name);
    }

    private static Map<String, Object> transform(Map<String, Object> source) {
        return new OrcidToRegimo().transform(source);
    }

    @Test
    void ringgoldAffiliationKeepsNameOnly() throws IOException {
        Map<String, Object> result = transform(fixture("orcid-record-ringgold.json"));
        assertEquals("Josiah Carberry", result.get("name"));
        assertEquals(
            Map.of("name", "Wesleyan University"),
            result.get("affiliated_with"));
        assertEquals(
            Map.of("identifier_value", ORCID_ID, "identifier_type", "orcid"),
            result.get("identifier"));
        assertEquals(3, result.size());
    }

    @Test
    void rorAffiliationKeepsNormalisedRorIdentifier() throws IOException {
        Map<String, Object> result = transform(fixture("orcid-record-ror.json"));
        assertEquals(
            Map.of(
                "name", "Karlsruhe Institute of Technology",
                "identifier", Map.of(
                    "identifier_value", "04t5xt781",
                    "identifier_type", "ror")),
            result.get("affiliated_with"));
    }

    @Test
    void creditNameTakesPrecedenceOverGivenAndFamily() throws IOException {
        Map<String, Object> result =
            transform(fixture("orcid-record-credit-name.json"));
        assertEquals("J. Carberry", result.get("name"));
        assertFalse(result.containsKey("affiliated_with"));
    }

    @Test
    void missingNameIsLoud() throws IOException {
        Map<String, Object> source = fixture("orcid-record-no-name.json");
        TransformationException exc = assertThrows(
            TransformationException.class, () -> transform(source));
        assertTrue(exc.getMessage().contains("no name"));
    }

    @Test
    void missingIdentifierIsLoud() throws IOException {
        Map<String, Object> source = fixture("orcid-record-credit-name.json");
        source.remove("orcid-identifier");
        TransformationException exc = assertThrows(
            TransformationException.class, () -> transform(source));
        assertTrue(exc.getMessage().contains("no persistent identifier"));
    }

    @Test
    void firstNamedEmploymentWins() throws IOException {
        Map<String, Object> source = fixture("orcid-record-ror.json");
        @SuppressWarnings("unchecked")
        Map<String, Object> employments = (Map<String, Object>)
            ((Map<String, Object>) source.get("activities-summary"))
                .get("employments");
        java.util.List<Object> groups = new java.util.ArrayList<>(
            (java.util.List<Object>) employments.get("affiliation-group"));
        Map<String, Object> unnamed = Map.of(
            "summaries", java.util.List.of(Map.of("employment-summary",
                Map.of("organization", Map.of("name", "  ")))));
        groups.add(0, unnamed);
        employments.put("affiliation-group", groups);

        Map<String, Object> result = transform(source);
        assertEquals(
            "Karlsruhe Institute of Technology",
            ((Map<?, ?>) result.get("affiliated_with")).get("name"));
    }
}
