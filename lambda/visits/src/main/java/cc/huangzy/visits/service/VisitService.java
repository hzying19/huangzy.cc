package cc.huangzy.visits.service;

import cc.huangzy.visits.dao.VisitCounterDao;

/** Counting rules: a new browser session counts once, other requests only read. */
public class VisitService {

    private final VisitCounterDao dao;

    public VisitService(VisitCounterDao dao) {
        this.dao = dao;
    }

    public long countVisit() {
        return dao.increment();
    }

    public long currentCount() {
        return dao.read();
    }
}
