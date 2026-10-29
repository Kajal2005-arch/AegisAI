package com.Ageis_AI.repository;

import com.Ageis_AI.model.HoneypotAttack;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Repository
public interface HoneypotAttackRepository extends JpaRepository<HoneypotAttack, UUID> {
    Page<HoneypotAttack> findAllByOrderByAttackTimeDesc(Pageable pageable);
    List<HoneypotAttack> findTop20ByOrderByAttackTimeDesc();
    List<HoneypotAttack> findByHoneypotIdOrderByAttackTimeDesc(UUID honeypotId);

    @Query("SELECT COUNT(DISTINCT h.attackerIp) FROM HoneypotAttack h")
    long countDistinctAttackerIps();

    @Query("SELECT h.attackerIp, COUNT(h) FROM HoneypotAttack h GROUP BY h.attackerIp ORDER BY COUNT(h) DESC")
    List<Object[]> findTopAttackerIps(Pageable pageable);

    @Query("SELECT h.honeypot.type, COUNT(h) FROM HoneypotAttack h GROUP BY h.honeypot.type")
    List<Object[]> countAttacksByHoneypotType();
}