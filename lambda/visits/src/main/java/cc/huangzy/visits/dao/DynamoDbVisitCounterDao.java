package cc.huangzy.visits.dao;

import java.util.Map;

import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ReturnValue;

/**
 * One item {pk: "site", count: N}. The increment is a single UpdateItem with ADD,
 * so concurrent requests never lose a count and no read-modify-write is needed.
 */
public class DynamoDbVisitCounterDao implements VisitCounterDao {

    private static final Map<String, AttributeValue> KEY = Map.of("pk", AttributeValue.fromS("site"));

    private final DynamoDbClient dynamo;
    private final String table;

    public DynamoDbVisitCounterDao(DynamoDbClient dynamo, String table) {
        this.dynamo = dynamo;
        this.table = table;
    }

    @Override
    public long increment() {
        var out = dynamo.updateItem(r -> r
                .tableName(table)
                .key(KEY)
                .updateExpression("ADD #c :one")
                .expressionAttributeNames(Map.of("#c", "count"))
                .expressionAttributeValues(Map.of(":one", AttributeValue.fromN("1")))
                .returnValues(ReturnValue.UPDATED_NEW));
        return Long.parseLong(out.attributes().get("count").n());
    }

    @Override
    public long read() {
        var item = dynamo.getItem(r -> r.tableName(table).key(KEY)).item();
        var count = item.get("count");
        return count == null ? 0 : Long.parseLong(count.n());
    }
}
