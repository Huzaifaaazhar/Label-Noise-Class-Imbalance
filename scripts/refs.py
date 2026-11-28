"""Single source of references (APA).  key -> (entry, how it was checked).
registry = DOI metadata matched on Crossref/DataCite; arxiv = record read on arXiv; proceedings = standard venue record,
no DOI to check automatically (verify by hand before submission)."""

import re
import unicodedata

REFS = {
    "tanvir2023": ("Abdullah-All-Tanvir, Ali Khandokar, I., Muzahidul Islam, A. K. M., Islam, S., & Shatabda, S. (2023). A gradient boosting classifier for purchase intention prediction of online shoppers. Heliyon, 9(4), e15163. https://doi.org/10.1016/j.heliyon.2023.e15163", "registry"),
    "baati2020": ("Baati, K., & Mohsil, M. (2020). Real-time prediction of online shoppers' purchasing intention using random forest. In Artificial Intelligence Applications and Innovations, IFIP Advances in Information and Communication Technology (pp. 43–51). Springer. https://doi.org/10.1007/978-3-030-49161-1_4", "registry"),
    "breiman2001": ("Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324", "registry"),
    "brishti2025": ("Brishti, F., Zhang, F., Mohammed, S., Bai, L., Wu, F., & Chen, B. (2025). Imbalanced classification with label noise: A systematic review and comparative analysis. ICT Express, 11(6), 1127–1145. https://doi.org/10.1016/j.icte.2025.09.011", "registry"),
    "brodley1999": ("Brodley, C. E., & Friedl, M. A. (1999). Identifying mislabeled training data. Journal of Artificial Intelligence Research, 11, 131–167. https://doi.org/10.1613/jair.606", "registry"),
    "carriero2025": ("Carriero, A., Luijken, K., de Hond, A., Moons, K. G. M., van Calster, B., & van Smeden, M. (2025). The harms of class imbalance corrections for machine learning based prediction models: A simulation study. Statistics in Medicine, 44(3–4), e10320. https://doi.org/10.1002/sim.10320", "registry"),
    "chawla2002": ("Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. Journal of Artificial Intelligence Research, 16, 321–357. https://doi.org/10.1613/jair.953", "registry"),
    "chen2021": ("Chen, B., Xia, S., Chen, Z., Wang, B., & Wang, G. (2021). RSMOTE: A self-adaptive robust SMOTE for imbalanced problems with label noise. Information Sciences, 553, 397–428. https://doi.org/10.1016/j.ins.2020.10.013", "registry"),
    "chibane2025": ("Chibane, I., George, T., Nodet, P., & Lemaire, V. (2026). Calibration improves detection of mislabeled examples. In Big Data Analytics and Knowledge Discovery, Lecture Notes in Computer Science (pp. 50–67). Springer. https://doi.org/10.1007/978-3-032-34896-8_5", "registry"),
    "davis2006": ("Davis, J., & Goadrich, M. (2006). The relationship between precision-recall and ROC curves. In Proceedings of the 23rd International Conference on Machine Learning (pp. 233–240). https://doi.org/10.1145/1143844.1143874", "registry"),
    "demsar2006": ("Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. Journal of Machine Learning Research, 7, 1–30.", "proceedings"),
    "dietterich2000": ("Dietterich, T. G. (2000). An experimental comparison of three methods for constructing ensembles of decision trees: Bagging, boosting, and randomization. Machine Learning, 40(2), 139–157. https://doi.org/10.1023/A:1007607513941", "registry"),
    "eisenburger2024": ("Eisenbürger, A., Otten, D., Hudde, A., & Hopfgartner, F. (2024). Training gradient boosted decision trees on tabular data containing label noise for classification tasks (arXiv:2409.08647). arXiv. https://arxiv.org/abs/2409.08647", "arxiv"),
    "elkan2001": ("Elkan, C. (2001). The foundations of cost-sensitive learning. In Proceedings of the 17th International Joint Conference on Artificial Intelligence (pp. 973–978).", "proceedings"),
    "elor2022": ("Elor, Y., & Averbuch-Elor, H. (2022). To SMOTE, or not to SMOTE? (arXiv:2201.08528). arXiv. https://arxiv.org/abs/2201.08528", "arxiv"),
    "esmeli2021": ("Esmeli, R., Bader-El-Den, M., & Abdullahi, H. (2021). Towards early purchase intention prediction in online session based retailing systems. Electronic Markets, 31(3), 697–715. https://doi.org/10.1007/s12525-020-00448-x", "registry"),
    "frenay2014": ("Frénay, B., & Verleysen, M. (2014). Classification in the presence of label noise: A survey. IEEE Transactions on Neural Networks and Learning Systems, 25(5), 845–869. https://doi.org/10.1109/TNNLS.2013.2292894", "registry"),
    "george2024": ("George, T., Nodet, P., Bondu, A., & Lemaire, V. (2024). Mislabeled examples detection viewed as probing machine learning models: Concepts, survey and extensive benchmark. Transactions on Machine Learning Research. https://arxiv.org/abs/2410.15772", "arxiv"),
    "he2009": ("He, H., & Garcia, E. A. (2009). Learning from imbalanced data. IEEE Transactions on Knowledge and Data Engineering, 21(9), 1263–1284. https://doi.org/10.1109/TKDE.2008.239", "registry"),
    "huang2022": ("Huang, Y., Bai, B., Zhao, S., Bai, K., & Wang, F. (2022). Uncertainty-aware learning against label noise on imbalanced datasets. Proceedings of the AAAI Conference on Artificial Intelligence, 36(6), 6960–6969. https://doi.org/10.1609/aaai.v36i6.20654", "registry"),
    "jang2026": ("Jang, J., Park, S., Nam, S., & Choi, D. (2026). Multi-view self-supervised learning for label-flipping robustness in tabular data: A comparative study. Applied Intelligence, 56(15), 466. https://doi.org/10.1007/s10489-026-07452-2", "registry"),
    "johnson2023": ("Johnson, J. M., Kennedy, R. K. L., & Khoshgoftaar, T. M. (2023). Learning from highly imbalanced big data with label noise. International Journal on Artificial Intelligence Tools, 32(5), 2360003. https://doi.org/10.1142/S0218213023600035", "registry"),
    "ke2017": ("Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In Advances in Neural Information Processing Systems 30.", "proceedings"),
    "kennedy2021": ("Kennedy, R. K. L., Johnson, J. M., & Khoshgoftaar, T. M. (2021). The effects of class label noise on highly-imbalanced big data. In 2021 IEEE 33rd International Conference on Tools with Artificial Intelligence (pp. 1427–1433). https://doi.org/10.1109/ICTAI52525.2021.00227", "registry"),
    "kim2025": ("Kim, J., Huang, C., & Liu, X. (2025). An empirical study on impact of label noise on synthetic tabular data generation. Machine Learning, 114(4), 90. https://doi.org/10.1007/s10994-024-06629-5", "registry"),
    "li2023": ("Li, Y., De-Arteaga, M., & Saar-Tsechansky, M. (2023). Mitigating label bias via decoupled confident learning. AI & HCI Workshop at the 40th International Conference on Machine Learning. https://arxiv.org/abs/2307.08945", "arxiv"),
    "liu2024": ("Liu, H., Sheng, M., Sun, Z., Yao, Y., Hua, X.-S., & Shen, H.-T. (2024). Learning with imbalanced noisy data by preventing bias in sample selection. IEEE Transactions on Multimedia, 26, 7426–7437. https://doi.org/10.1109/TMM.2024.3368910", "registry"),
    "long2010": ("Long, P. M., & Servedio, R. A. (2010). Random classification noise defeats all convex potential boosters. Machine Learning, 78(3), 287–304. https://doi.org/10.1007/s10994-009-5165-z", "registry"),
    "lu2023": ("Lu, Y., Zhang, Y., Han, B., Cheung, Y.-M., & Wang, H. (2023). Label-noise learning with intrinsically long-tailed data. In Proceedings of the IEEE/CVF International Conference on Computer Vision (pp. 1369–1378). https://doi.org/10.1109/ICCV51070.2023.00132", "registry"),
    "menon2015": ("Menon, A. K., van Rooyen, B., Ong, C. S., & Williamson, R. C. (2015). Learning from corrupted binary labels via class-probability estimation. In Proceedings of the 32nd International Conference on Machine Learning (PMLR 37, pp. 125–134).", "proceedings"),
    "menon2021": ("Menon, A. K., Jayasumana, S., Rawat, A. S., Jain, H., Veit, A., & Kumar, S. (2021). Long-tail learning via logit adjustment. In International Conference on Learning Representations. https://arxiv.org/abs/2007.07314", "arxiv"),
    "mokryn2019": ("Mokryn, O., Bogina, V., & Kuflik, T. (2019). Will this session end with a purchase? Inferring current purchase intent of anonymous visitors. Electronic Commerce Research and Applications, 34, 100836. https://doi.org/10.1016/j.elerap.2019.100836", "registry"),
    "moro2011": ("Moro, S., Laureano, R., & Cortez, P. (2011). Using data mining for bank direct marketing: An application of the CRISP-DM methodology. In Proceedings of the European Simulation and Modelling Conference (pp. 117–121). EUROSIS. http://hdl.handle.net/1822/14838", "proceedings"),
    "moro2014": ("Moro, S., Cortez, P., & Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. Decision Support Systems, 62, 22–31. https://doi.org/10.1016/j.dss.2014.03.001", "registry"),
    "bankdata": ("Moro, S., Rita, P., & Cortez, P. (2014). Bank marketing [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306", "registry"),
    "nadeau2003": ("Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. Machine Learning, 52(3), 239–281. https://doi.org/10.1023/A:1024068626366", "registry"),
    "natarajan2013": ("Natarajan, N., Dhillon, I. S., Ravikumar, P. K., & Tewari, A. (2013). Learning with noisy labels. In Advances in Neural Information Processing Systems 26.", "proceedings"),
    "nazaretyan2025": ("Nazaretyan, L., Leser, U., & Kircher, M. (2025). Benchmarking machine learning methods for the identification of mislabeled data. Artificial Intelligence Review, 58(10), 310. https://doi.org/10.1007/s10462-025-11293-9", "registry"),
    "niculescu2005": ("Niculescu-Mizil, A., & Caruana, R. (2005). Predicting good probabilities with supervised learning. In Proceedings of the 22nd International Conference on Machine Learning (pp. 625–632). https://doi.org/10.1145/1102351.1102430", "registry"),
    "northcutt2021": ("Northcutt, C. G., Jiang, L., & Chuang, I. L. (2021). Confident learning: Estimating uncertainty in dataset labels. Journal of Artificial Intelligence Research, 70, 1373–1411. https://doi.org/10.1613/jair.1.12125", "registry"),
    "patrini2017": ("Patrini, G., Rozza, A., Menon, A. K., Nock, R., & Qu, L. (2017). Making deep neural networks robust to label noise: A loss correction approach. In IEEE Conference on Computer Vision and Pattern Recognition (pp. 2233–2241). https://doi.org/10.1109/CVPR.2017.240", "registry"),
    "pedregosa2011": ("Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.", "proceedings"),
    "pickler2025": ("Pickler, H., Kamassury, J. K. S., & Silva, D. (2025). Benchmarking noisy label detection methods (arXiv:2510.16211). arXiv. https://arxiv.org/abs/2510.16211", "arxiv"),
    "saito2015": ("Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432. https://doi.org/10.1371/journal.pone.0118432", "registry"),
    "shoppersdata": ("Sakar, C., & Kastro, Y. (2018). Online shoppers purchasing intention dataset [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q", "registry"),
    "sakar2019": ("Sakar, C. O., Polat, S. O., Katircioglu, M., & Kastro, Y. (2019). Real-time prediction of online shoppers' purchasing intention using multilayer perceptron and LSTM recurrent neural networks. Neural Computing and Applications, 31, 6893–6908. https://doi.org/10.1007/s00521-018-3523-0", "registry"),
    "saez2015": ("Sáez, J. A., Luengo, J., Stefanowski, J., & Herrera, F. (2015). SMOTE–IPF: Addressing the noisy and borderline examples problem in imbalanced classification by a re-sampling method with filtering. Information Sciences, 291, 184–203. https://doi.org/10.1016/j.ins.2014.08.051", "registry"),
    "seiffert2014": ("Seiffert, C., Khoshgoftaar, T. M., Van Hulse, J., & Folleco, A. (2014). An empirical study of the classification performance of learners on imbalanced and noisy software quality data. Information Sciences, 259, 571–595. https://doi.org/10.1016/j.ins.2010.12.016", "registry"),
    "song2023": ("Song, H., Kim, M., Park, D., Shin, Y., & Lee, J.-G. (2023). Learning from noisy labels with deep neural networks: A survey. IEEE Transactions on Neural Networks and Learning Systems, 34(11), 8135–8153. https://doi.org/10.1109/TNNLS.2022.3152527", "registry"),
    "goorbergh2022": ("van den Goorbergh, R., van Smeden, M., Timmerman, D., & Van Calster, B. (2022). The harm of class imbalance corrections for risk prediction models: Illustration and simulation using logistic regression. Journal of the American Medical Informatics Association, 29(9), 1525–1534. https://doi.org/10.1093/jamia/ocac093", "registry"),
    "vanhulse2009": ("Van Hulse, J., & Khoshgoftaar, T. (2009). Knowledge discovery from imbalanced and noisy data. Data & Knowledge Engineering, 68(12), 1513–1542. https://doi.org/10.1016/j.datak.2009.08.005", "registry"),
    "zhang2024": ("Zhang, L., Tian, Z.-H., Zhou, W., & Wang, W. (2024). Learning from long-tailed noisy data with sample selection and balanced loss. In Proceedings of the Thirty-Third International Joint Conference on Artificial Intelligence (pp. 5471–5480). https://doi.org/10.24963/ijcai.2024/605", "registry"),
}


def reference_list(text):
    """APA reference list (alphabetical) of every work whose author-year citation appears in `text`."""
    forms = lambda c: (c, re.sub(r", (\d{4})$", r" (\g<1>)", c))       # (A, 2019) or A (2019)
    missing = [k for k in REFS if not any(f in text for f in forms(CITE[k]))]
    plain = lambda e: unicodedata.normalize("NFKD", e).encode("ascii", "ignore").decode().lower()   # Sáez files as Saez
    return sorted((REFS[k][0] for k in REFS if k not in missing), key=plain), missing


# The in-text form used in the prose; reference_list() looks for exactly these strings.
CITE = {
    "tanvir2023": "Abdullah-All-Tanvir et al., 2023", "baati2020": "Baati & Mohsil, 2020", "breiman2001": "Breiman, 2001",
    "brishti2025": "Brishti et al., 2025", "brodley1999": "Brodley & Friedl, 1999", "carriero2025": "Carriero et al., 2025",
    "chawla2002": "Chawla et al., 2002", "chen2021": "Chen et al., 2021", "chibane2025": "Chibane et al., 2026",
    "davis2006": "Davis & Goadrich, 2006", "demsar2006": "Demšar, 2006", "dietterich2000": "Dietterich, 2000",
    "eisenburger2024": "Eisenbürger et al., 2024", "elkan2001": "Elkan, 2001", "elor2022": "Elor & Averbuch-Elor, 2022",
    "esmeli2021": "Esmeli et al., 2021", "frenay2014": "Frénay & Verleysen, 2014", "george2024": "George et al., 2024",
    "he2009": "He & Garcia, 2009", "huang2022": "Huang et al., 2022", "jang2026": "Jang et al., 2026",
    "johnson2023": "Johnson et al., 2023", "ke2017": "Ke et al., 2017", "kennedy2021": "Kennedy et al., 2021",
    "kim2025": "Kim et al., 2025", "li2023": "Li et al., 2023", "liu2024": "Liu et al., 2024",
    "long2010": "Long & Servedio, 2010", "lu2023": "Lu et al., 2023", "menon2015": "Menon et al., 2015",
    "menon2021": "Menon et al., 2021", "mokryn2019": "Mokryn et al., 2019", "moro2011": "Moro et al., 2011",
    "moro2014": "Moro, Cortez, & Rita, 2014", "bankdata": "Moro, Rita, & Cortez, 2014", "nadeau2003": "Nadeau & Bengio, 2003",
    "natarajan2013": "Natarajan et al., 2013", "nazaretyan2025": "Nazaretyan et al., 2025",
    "niculescu2005": "Niculescu-Mizil & Caruana, 2005", "northcutt2021": "Northcutt et al., 2021",
    "patrini2017": "Patrini et al., 2017", "pedregosa2011": "Pedregosa et al., 2011", "pickler2025": "Pickler et al., 2025",
    "saito2015": "Saito & Rehmsmeier, 2015", "shoppersdata": "Sakar & Kastro, 2018", "sakar2019": "Sakar et al., 2019",
    "saez2015": "Sáez et al., 2015", "seiffert2014": "Seiffert et al., 2014", "song2023": "Song et al., 2023",
    "goorbergh2022": "van den Goorbergh et al., 2022", "vanhulse2009": "Van Hulse & Khoshgoftaar, 2009",
    "zhang2024": "Zhang et al., 2024",
}
assert set(CITE) == set(REFS)
