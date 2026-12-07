package cc.huangzy.visits.config;

import java.util.Objects;

import cc.huangzy.visits.dao.DynamoDbVisitCounterDao;
import cc.huangzy.visits.service.VisitService;
import software.amazon.awssdk.http.urlconnection.UrlConnectionHttpClient;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;

/**
 * Builds the real objects once per execution environment. With SnapStart this runs
 * during the init phase, so the result is part of the snapshot.
 * Environment: TABLE, ORIGIN_SECRET (AWS_REGION is set by Lambda).
 */
public final class AppConfig {

    private AppConfig() {
    }

    public static DynamoDbClient dynamoDbClient() {
        return DynamoDbClient.builder()
                .region(Region.of(env("AWS_REGION")))
                .httpClient(UrlConnectionHttpClient.create())
                .build();
    }

    public static VisitService visitService(DynamoDbClient client) {
        return new VisitService(new DynamoDbVisitCounterDao(client, env("TABLE")));
    }

    public static String originSecret() {
        return System.getenv().getOrDefault("ORIGIN_SECRET", "");
    }

    private static String env(String name) {
        return Objects.requireNonNull(System.getenv(name), name + " is not set");
    }
}
