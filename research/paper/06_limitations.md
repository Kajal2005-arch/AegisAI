# 6. Limitations and Future Work

<!-- DRAFTING SCAFFOLD — DO NOT WRITE FULL TEXT UNTIL OUTLINE IS APPROVED -->

## 6.1 Methodological Limitations
1. **Controlled Resampling Size ($N=10,000$)**:
   - Benchmark partitions were standardized at 10,000 samples (8,000 train, 2,000 test) to ensure computationally feasible swarm intelligence search (ACO/PSO) and repeated 15-fold cross-validation. [VERIFY FROM MASTER MATRIX]
2. **Decision Tree Proxy in ACO/PSO Swarm Search**:
   - Heuristic search utilized a single `DecisionTreeClassifier(max_depth=6)` proxy evaluator to explore the $2^{42}$ feature subset space efficiently, followed by full ensemble training on the selected subset. [VERIFY FROM MASTER MATRIX]
3. **Minority Attack Class Sample Support in UNSW-NB15**:
   - Rare attack subclasses in the 2,000-sample test partition (Backdoor: 9 flows, Shellcode: 12 flows, Worms: 0 flows) have higher variance due to low sample representation. [VERIFY FROM MASTER MATRIX]
4. **Cross-Dataset Semantic Feature Harmonization**:
   - Feature mapping between UNSW-NB15 and CICIDS2017 was restricted to 8 direct and 12 expanded core flow features, excluding dataset-specific header flags and state metrics. [VERIFY FROM MASTER MATRIX]
5. **Static Tabular Modeling**:
   - Tabular flow representations capture aggregate session statistics but omit fine-grained packet payload sequences. [CITATION REQUIRED]

## 6.2 Future Research Directions
- Scaling swarm metaheuristics to multi-million flow datasets using distributed Ray/Spark clusters. [CITATION REQUIRED]
- Integrating online continuous learning to adapt dynamically to evolving network traffic and mitigate domain shift. [CITATION REQUIRED]
- Exploring hardware-accelerated packet capture frameworks (eBPF/XDP, DPDK) for 100 Gbps line-rate deployment. [CITATION REQUIRED]
- Combining tabular flow telemetry with deep sequence models for multi-modal encrypted payload analysis. [CITATION REQUIRED]
