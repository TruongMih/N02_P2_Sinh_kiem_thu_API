package baseline;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class ApiCoverageTest {

    static class ApiEndpoint {
        final String method;
        final String path;

        ApiEndpoint(String method, String path) {
            this.method = method;
            this.path = path;
        }
    }

    private final List<ApiEndpoint> baselineApis = List.of(
        new ApiEndpoint("POST", "/api/v1/token/kiem-tra"),
        new ApiEndpoint("GET", "/api/v1/danh-muc/{ma_danh_muc}"),
        new ApiEndpoint("POST", "/api/v1/dot-dong-bo/chuan-bi")
    );

    @Test
    void baselineMustContainThreeApiEndpoints() {
        assertEquals(3, baselineApis.size());
    }

    @Test
    void everyEndpointMustHaveMethodAndPath() {
        for (ApiEndpoint api : baselineApis) {
            assertNotNull(api.method);
            assertFalse(api.method.isBlank());
            assertNotNull(api.path);
            assertTrue(api.path.startsWith("/api/"));
        }
    }

    @Test
    void baselineMustNotContainDuplicateMethodPathPairs() {
        long uniqueCount = baselineApis.stream()
            .map(api -> api.method + " " + api.path)
            .distinct()
            .count();

        assertEquals(baselineApis.size(), uniqueCount);
    }
}
