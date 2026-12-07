package cc.huangzy.visits.dao;

/** Storage for the site's visit count. */
public interface VisitCounterDao {

    /** Adds one and returns the new count (atomic). */
    long increment();

    /** Returns the current count, or 0 if nothing was counted yet. */
    long read();
}
