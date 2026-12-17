"""Writes references.tex in the style of the template, numbered in order of first citation."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = {
    "ji": r"Ji, Z., N. Lee, R. Frieske, T. Yu, D. Su, Y. Xu, E. Ishii, Y. J. Bang, A. Madotto and P. Fung, ``Survey of Hallucination in Natural Language Generation'', \emph{ACM Computing Surveys}, Vol. 55, No. 12, pp. 1--38, 2023.",
    "panickssery": r"Panickssery, A., S. R. Bowman and S. Feng, ``LLM Evaluators Recognize and Favor Their Own Generations'', \emph{Advances in Neural Information Processing Systems 37}, 2024.",
    "bloom": r"Bloom, B. S., ``The 2 Sigma Problem: The Search for Methods of Group Instruction as Effective as One-to-One Tutoring'', \emph{Educational Researcher}, Vol. 13, No. 6, pp. 4--16, 1984.",
    "vanlehn": r"VanLehn, K., ``The Relative Effectiveness of Human Tutoring, Intelligent Tutoring Systems, and Other Tutoring Systems'', \emph{Educational Psychologist}, Vol. 46, No. 4, pp. 197--221, 2011.",
    "kulik": r"Kulik, J. A. and J. D. Fletcher, ``Effectiveness of Intelligent Tutoring Systems: A Meta-Analytic Review'', \emph{Review of Educational Research}, Vol. 86, No. 1, pp. 42--78, 2016.",
    "doignon": r"Doignon, J.-P. and J.-C. Falmagne, ``Spaces for the Assessment of Knowledge'', \emph{International Journal of Man-Machine Studies}, Vol. 23, No. 2, pp. 175--196, 1985.",
    "matayoshi": r"Doble, C., J. Matayoshi, E. Cosyn, H. Uzun and A. Karami, ``A Data-Based Simulation Study of Reliability for an Adaptive Assessment Based on Knowledge Space Theory'', \emph{International Journal of Artificial Intelligence in Education}, Vol. 29, No. 2, pp. 258--282, 2019.",
    "corbett": r"Corbett, A. T. and J. R. Anderson, ``Knowledge Tracing: Modeling the Acquisition of Procedural Knowledge'', \emph{User Modeling and User-Adapted Interaction}, Vol. 4, No. 4, pp. 253--278, 1995.",
    "kasneci": r"Kasneci, E., K. Seßler, S. Küchemann, M. Bannert \emph{et al.}, ``ChatGPT for Good? On Opportunities and Challenges of Large Language Models for Education'', \emph{Learning and Individual Differences}, Vol. 103, 102274, 2023.",
    "kestin": r"Kestin, G., K. Miller, A. Klales, T. Milbourne and G. Ponti, ``AI Tutoring Outperforms In-Class Active Learning: An RCT Introducing a Novel Research-Based Design in an Authentic Educational Setting'', \emph{Scientific Reports}, Vol. 15, 2025.",
    "maic": r"Yu, J., Z. Zhang, D. Zhang-Li, S. Tu \emph{et al.}, ``From MOOC to MAIC: Reshaping Online Teaching and Learning through LLM-Driven Agents'', arXiv:2409.03512, 2024.",
    "netland": r"Netland, T., O. von Dzengelevski, K. Tesch and D. Kwasnitschka, ``Comparing Human-Made and AI-Generated Teaching Videos: An Experimental Study on Learning Effects'', \emph{Computers \& Education}, Vol. 224, 105164, 2025.",
    "sitzmann": r"Sitzmann, T., K. Kraiger, D. Stewart and R. Wisher, ``The Comparative Effectiveness of Web-Based and Classroom Instruction: A Meta-Analysis'', \emph{Personnel Psychology}, Vol. 59, No. 3, pp. 623--664, 2006.",
    "lynch": r"Lynch, D. and M. DeGennaro, ``Using a Random Controlled Trial to Explore the Impact of AI-Enabled Learning'', \emph{International Journal of Advanced Corporate Learning}, Vol. 17, No. 4, pp. 58--68, 2024.",
    "novak": r"Novak, J. D. and A. J. Cañas, ``The Theory Underlying Concept Maps and How to Construct and Use Them'', Technical Report IHMC CmapTools 2006-01 Rev 01-2008, Florida Institute for Human and Machine Cognition, 2008.",
    "yang": r"Yang, T., B. Ren, C. Gu, T. He, B. Ma and S. Konomi, ``Leveraging LLMs for Automated Extraction and Structuring of Educational Concepts and Relationships'', \emph{Machine Learning and Knowledge Extraction}, Vol. 7, No. 3, 103, 2025.",
    "richland": r"Richland, L. E., N. Kornell and L. S. Kao, ``The Pretesting Effect: Do Unsuccessful Retrieval Attempts Enhance Learning?'', \emph{Journal of Experimental Psychology: Applied}, Vol. 15, No. 3, pp. 243--257, 2009.",
    "walkington": r"Walkington, C. A., ``Using Adaptive Learning Technologies to Personalize Instruction to Student Interests: The Impact of Relevant Contexts on Performance and Learning Outcomes'', \emph{Journal of Educational Psychology}, Vol. 105, No. 4, pp. 932--945, 2013.",
    "mayer": r"Mayer, R. E., \emph{Multimedia Learning}, Cambridge University Press, 3rd edition, 2020.",
    "schroeder": r"Schroeder, N. L., O. O. Adesope and R. B. Gilbert, ``How Effective are Pedagogical Agents for Learning? A Meta-Analytic Review'', \emph{Journal of Educational Computing Research}, Vol. 49, No. 1, pp. 1--39, 2013.",
    "zheng": r"Zheng, L., W.-L. Chiang, Y. Sheng, S. Zhuang \emph{et al.}, ``Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena'', \emph{Advances in Neural Information Processing Systems 36, Datasets and Benchmarks Track}, 2023.",
    "factscore": r"Min, S., K. Krishna, X. Lyu, M. Lewis, W. Yih, P. W. Koh, M. Iyyer, L. Zettlemoyer and H. Hajishirzi, ``FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation'', \emph{Proceedings of EMNLP 2023}, pp. 12076--12100, 2023.",
    "haladyna": r"Haladyna, T. M., S. M. Downing and M. C. Rodriguez, ``A Review of Multiple-Choice Item-Writing Guidelines for Classroom Assessment'', \emph{Applied Measurement in Education}, Vol. 15, No. 3, pp. 309--333, 2002.",
    "bradley": r"Bradley, R. A. and M. E. Terry, ``Rank Analysis of Incomplete Block Designs: I. The Method of Paired Comparisons'', \emph{Biometrika}, Vol. 39, No. 3/4, pp. 324--345, 1952.",
    "krippendorff": r"Krippendorff, K., \emph{Content Analysis: An Introduction to Its Methodology}, Sage, 2nd edition, 2004.",
    "atesman": r"Ateşman, E., ``Türkçede Okunabilirliğin Ölçülmesi'', \emph{Dil Dergisi}, No. 58, pp. 71--74, 1997.",
}
order = []
for group in re.findall(r"\\cite\{([^}]+)\}", (HERE / "report.tex").read_text("utf-8")):
    for key in group.split(","):
        if key.strip() not in order:
            order.append(key.strip())
assert set(order) == set(R), set(order) ^ set(R)
out = ["\\clearpage\\phantomsection\\addcontentsline{toc}{chapter}{REFERENCES}",
       "\\renewcommand{\\bibname}{REFERENCES}", "\\begin{thebibliography}{99}",
       "\\makeatletter\\renewcommand{\\@biblabel}[1]{#1.}\\makeatother"]
out += [f"\\bibitem{{{k}}} {R[k]}" for k in order] + ["\\end{thebibliography}"]
(HERE / "references.tex").write_text("\n".join(out) + "\n", "utf-8")
