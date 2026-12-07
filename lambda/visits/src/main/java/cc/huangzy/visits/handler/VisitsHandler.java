package cc.huangzy.visits.handler;

import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import java.util.Map;

import org.crac.Context;
import org.crac.Core;
import org.crac.Resource;

import cc.huangzy.visits.config.AppConfig;
import cc.huangzy.visits.service.VisitService;
import com.amazonaws.services.lambda.runtime.RequestHandler;
import com.amazonaws.services.lambda.runtime.events.APIGatewayV2HTTPEvent;
import com.amazonaws.services.lambda.runtime.events.APIGatewayV2HTTPResponse;

/**
 * GET /api/visits → current count; POST /api/visits → count + 1.
 * CloudFront → API Gateway (HTTP API) → this handler → DynamoDB.
 */
public class VisitsHandler implements RequestHandler<APIGatewayV2HTTPEvent, APIGatewayV2HTTPResponse>, Resource {

    private static final Map<String, String> HEADERS = Map.of(
            "content-type", "application/json",
            "cache-control", "no-store");

    private final VisitService service;
    private final byte[] originSecret;

    /** Used by the Lambda runtime: builds the real objects and registers the SnapStart hook. */
    public VisitsHandler() {
        this(AppConfig.visitService(AppConfig.dynamoDbClient()), AppConfig.originSecret());
        Core.getGlobalContext().register(this);
    }

    /** Used by tests. */
    public VisitsHandler(VisitService service, String originSecret) {
        this.service = service;
        this.originSecret = originSecret.getBytes(StandardCharsets.UTF_8);
    }

    @Override
    public APIGatewayV2HTTPResponse handleRequest(APIGatewayV2HTTPEvent event, com.amazonaws.services.lambda.runtime.Context ctx) {
        // Only requests that came through CloudFront carry the secret header.
        var headers = event.getHeaders() == null ? Map.<String, String>of() : event.getHeaders();
        if (!fromCloudFront(headers.get("x-origin-verify"))) {
            return json(403, "{\"error\":\"forbidden\"}");
        }

        var http = event.getRequestContext() == null ? null : event.getRequestContext().getHttp();
        var method = http == null ? "" : http.getMethod();
        try {
            return switch (method) {
                case "POST" -> json(200, "{\"count\":" + service.countVisit() + "}");
                case "GET" -> json(200, "{\"count\":" + service.currentCount() + "}");
                default -> json(405, "{\"error\":\"method_not_allowed\"}");
            };
        } catch (RuntimeException e) {
            // Log the type only; the client gets no details.
            System.err.println("{\"msg\":\"db error\",\"error\":\"" + e.getClass().getSimpleName() + "\"}");
            return json(500, "{\"error\":\"internal\"}");
        }
    }

    /** Constant-time compare; an empty configured secret rejects everything. */
    private boolean fromCloudFront(String header) {
        if (originSecret.length == 0 || header == null) {
            return false;
        }
        return MessageDigest.isEqual(originSecret, header.getBytes(StandardCharsets.UTF_8));
    }

    private static APIGatewayV2HTTPResponse json(int status, String body) {
        return APIGatewayV2HTTPResponse.builder()
                .withStatusCode(status)
                .withHeaders(HEADERS)
                .withBody(body)
                .build();
    }

    /**
     * SnapStart priming: one read before the snapshot loads and JIT-warms the SDK classes
     * (serialization, signing, HTTP), so the first real request after a restore is fast.
     * A read never changes the count.
     */
    @Override
    public void beforeCheckpoint(Context<? extends Resource> context) {
        try {
            service.currentCount();
        } catch (RuntimeException e) {
            System.err.println("{\"msg\":\"priming failed\",\"error\":\"" + e.getClass().getSimpleName() + "\"}");
        }
    }

    @Override
    public void afterRestore(Context<? extends Resource> context) {
        // Nothing to refresh: the SDK resolves credentials lazily and the HTTP client reconnects.
    }
}
