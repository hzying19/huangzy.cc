package cc.huangzy.visits.handler;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

import org.junit.jupiter.api.Test;

import cc.huangzy.visits.dao.VisitCounterDao;
import cc.huangzy.visits.service.VisitService;
import com.amazonaws.services.lambda.runtime.events.APIGatewayV2HTTPEvent;
import com.amazonaws.services.lambda.runtime.events.APIGatewayV2HTTPEvent.RequestContext;
import com.amazonaws.services.lambda.runtime.events.APIGatewayV2HTTPEvent.RequestContext.Http;

class VisitsHandlerTest {

    private static final String SECRET = "s3cret";

    /** In-memory counter, like the DynamoDB item. */
    static class FakeDao implements VisitCounterDao {
        final AtomicLong n;
        FakeDao(long start) { n = new AtomicLong(start); }
        @Override public long increment() { return n.incrementAndGet(); }
        @Override public long read() { return n.get(); }
    }

    static class FailingDao implements VisitCounterDao {
        @Override public long increment() { throw new IllegalStateException("boom"); }
        @Override public long read() { throw new IllegalStateException("boom"); }
    }

    private static VisitsHandler handler(VisitCounterDao dao, String secret) {
        return new VisitsHandler(new VisitService(dao), secret);
    }

    private static APIGatewayV2HTTPEvent event(String method, String secret) {
        Map<String, String> headers = new HashMap<>();
        if (secret != null) {
            headers.put("x-origin-verify", secret);
        }
        var http = Http.builder().withMethod(method).build();
        return APIGatewayV2HTTPEvent.builder()
                .withHeaders(headers)
                .withRequestContext(RequestContext.builder().withHttp(http).build())
                .build();
    }

    @Test
    void rejectsRequestsWithoutTheOriginSecret() {
        var h = handler(new FakeDao(0), SECRET);
        assertEquals(403, h.handleRequest(event("GET", null), null).getStatusCode());
        assertEquals(403, h.handleRequest(event("GET", "wrong"), null).getStatusCode());
    }

    @Test
    void rejectsEverythingWhenTheSecretIsNotConfigured() {
        var h = handler(new FakeDao(0), "");
        assertEquals(403, h.handleRequest(event("GET", ""), null).getStatusCode());
    }

    @Test
    void postIncrementsAndGetReads() {
        var h = handler(new FakeDao(41), SECRET);
        assertEquals("{\"count\":42}", h.handleRequest(event("POST", SECRET), null).getBody());
        assertEquals("{\"count\":42}", h.handleRequest(event("GET", SECRET), null).getBody());
    }

    @Test
    void otherMethodsGet405() {
        var h = handler(new FakeDao(0), SECRET);
        assertEquals(405, h.handleRequest(event("DELETE", SECRET), null).getStatusCode());
    }

    @Test
    void databaseErrorsBecome500WithoutDetails() {
        var r = handler(new FailingDao(), SECRET).handleRequest(event("POST", SECRET), null);
        assertEquals(500, r.getStatusCode());
        assertEquals("{\"error\":\"internal\"}", r.getBody());
    }

    @Test
    void responsesAreNotCached() {
        var r = handler(new FakeDao(0), SECRET).handleRequest(event("GET", SECRET), null);
        assertEquals("no-store", r.getHeaders().get("cache-control"));
        assertEquals("application/json", r.getHeaders().get("content-type"));
    }

    @Test
    void missingHeadersOrContextDoNotCrash() {
        var h = handler(new FakeDao(0), SECRET);
        assertEquals(403, h.handleRequest(new APIGatewayV2HTTPEvent(), null).getStatusCode());
        var noContext = APIGatewayV2HTTPEvent.builder().withHeaders(Map.of("x-origin-verify", SECRET)).build();
        assertEquals(405, h.handleRequest(noContext, null).getStatusCode());
    }

    @Test
    void primingOnlyReads() {
        var dao = new FakeDao(7);
        handler(dao, SECRET).beforeCheckpoint(null);
        assertEquals(7, dao.read());
    }
}
