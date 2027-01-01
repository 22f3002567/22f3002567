"""What counts as proof of each skill.

py / js   the library must be imported AND used
deps      the library must be listed in package.json
files     a file name pattern
text      a pattern that must appear in real code (comments are ignored)
repo      a pattern in the repository's own name
lines     a programming language: file endings, needs at least 50 real lines
needs     at least one of these must appear too, so a one-line check does not count
usage     where the skill is used most, so the link opens the best file
count     (pattern, one, many): the small number shown next to the link
tags      repository topics on GitHub that also count
top       shown first; the rest go under "More skills"
"""
AREAS = ["Languages", "Backend", "Frontend", "AI and machine learning", "Data", "Practice"]


def skill(name, area, **rule):
    return dict(name=name, area=area, **rule)


SKILLS = [
    # Languages
    skill("Python", "Languages", top=1, lines=[".py", ".ipynb"], tags=["python"]),
    skill("Java", "Languages", top=1, lines=[".java"], tags=["java"]),
    skill("TypeScript", "Languages", top=1, lines=[".ts", ".tsx"], tags=["typescript"]),
    skill("JavaScript", "Languages", top=1, lines=[".js", ".jsx", ".mjs"], tags=["javascript"]),
    skill("C++", "Languages", top=1, lines=[".cpp", ".cc", ".cxx", ".hpp"], tags=["cpp"]),
    skill("C", "Languages", lines=[".c"], tags=["c"]),
    skill("SQL", "Languages", top=1, lines=[".sql"], tags=["sql"]),
    skill("Go", "Languages", lines=[".go"], tags=["go", "golang"]),
    skill("Rust", "Languages", lines=[".rs"], tags=["rust"]),
    skill("Kotlin", "Languages", lines=[".kt"], tags=["kotlin"]),
    skill("R", "Languages", lines=[".r"], tags=["r"]),
    skill("HTML and CSS", "Languages", lines=[".html", ".css"], tags=["html", "css"]),
    # Backend
    skill("Flask", "Backend", top=1, py=["flask"], usage=r"@\w+\.(route|get|post|put|delete|patch)\(",
          count=(r"^\s*@\w+\.(route|get|post|put|delete|patch)\(", "route", "routes"), tags=["flask"]),
    skill("REST APIs", "Backend", top=1, text=r"\bjsonify\(|response_model=|JSONResponse\(|@RestController|res\.json\(|NextResponse\.json\(", tags=["rest-api", "api"]),
    skill("FastAPI", "Backend", top=1, py=["fastapi"], usage=r"@\w+\.(get|post|put|delete|patch)\(",
          count=(r"^\s*@\w+\.(get|post|put|delete|patch)\(", "route", "routes"), tags=["fastapi"]),
    skill("Django", "Backend", top=1, py=["django"], usage=r"models\.Model|path\(", tags=["django"]),
    skill("Spring Boot", "Backend", top=1, text=r"import org\.springframework", tags=["spring-boot", "spring"]),
    skill("Node.js, Express", "Backend", top=1, js=["express"], usage=r"\b(app|router)\.(get|post|put|delete|patch)\(",
          count=(r"\b(?:app|router)\.(?:get|post|put|delete|patch)\(\s*['\"`]", "route", "routes"), tags=["express", "nodejs"]),
    skill("Databases, SQLAlchemy", "Backend", top=1, py=["sqlalchemy", "flask_sqlalchemy"],
          usage=r"db\.(Model|Column|relationship)|mapped_column|DeclarativeBase|declarative_base",
          count=(r"^class \w+\((?:db\.Model|Base)\b", "table", "tables"), tags=["sqlalchemy"]),
    skill("PostgreSQL, Supabase", "Backend", top=1, js=["@supabase/supabase-js", "@supabase/ssr", "pg", "postgres", "@neondatabase/serverless"],
          py=["psycopg2", "psycopg", "asyncpg"], usage=r"\.from\(", tags=["postgresql", "supabase"]),
    skill("Prisma, Drizzle", "Backend", js=["@prisma/client", "drizzle-orm"], usage=r"^model \w+|pgTable\(",
          count=(r"^model \w+ \{|= pgTable\(", "table", "tables"), tags=["prisma", "drizzle"]),
    skill("MongoDB", "Backend", top=1, js=["mongoose", "mongodb"], py=["pymongo", "motor"], usage=r"Schema\(", tags=["mongodb"]),
    skill("Celery, background jobs", "Backend", top=1, py=["celery"], usage=r"@\w+\.task|crontab\(|\.delay\(",
          count=(r"^\s*@\w+\.task\b|^\s*@shared_task", "job", "jobs"), tags=["celery"]),
    skill("Redis, caching", "Backend", top=1, py=["redis", "flask_caching"], js=["redis", "ioredis"], usage=r"cache\.(cached|get|set|clear)|@cache", tags=["redis"]),
    skill("Login and user roles", "Backend", top=1, py=["flask_login", "flask_jwt_extended", "authlib"], js=["next-auth", "passport", "jsonwebtoken"],
          text=r"supabase\.auth\.\w+|@PreAuthorize", usage=r"@login_required|@jwt_required|current_user|generate_password_hash|\brole\b", tags=["authentication"]),
    skill("JWT", "Backend", py=["flask_jwt_extended", "jwt", "jose"], js=["jsonwebtoken", "jose"], usage=r"@jwt_required|create_access_token|jwt\.(sign|verify|encode|decode)", tags=["jwt"]),
    skill("Google and OAuth sign-in", "Backend", js=["next-auth", "passport"], py=["authlib"], text=r"signInWithOAuth", usage=r"NextAuth\(|signIn\(|providers:", tags=["oauth"]),
    skill("Email automation", "Backend", py=["flask_mail", "smtplib", "resend", "sendgrid"], js=["nodemailer", "resend"], usage=r"mail\.send|sendMail\("),
    skill("Web security", "Backend", top=1, files=r"(^|/)security/[^/]+\.(ts|js|py|java)$", text=r"Content-Security-Policy|\brate_?limit(er)?\b\s*[.(]|\bcsrf_?protect", usage=r"Content-Security-Policy|rate_?limit", tags=["web-security", "security"]),
    # Frontend
    skill("React", "Frontend", top=1, js=["react"], files=r"\.(tsx|jsx)$", count_files=(r"\.(tsx|jsx)$", "component file", "component files"), tags=["react"]),
    skill("Next.js", "Frontend", top=1, js=["next"], count_files=(r"(^|/)page\.(tsx|jsx|js)$", "page", "pages"), tags=["nextjs"]),
    skill("Vue", "Frontend", top=1, js=["vue"], files=r"\.vue$", text=r"\bVue\.createApp|=\s*Vue\b", usage=r"template:|createApp\(|Vue\.", tags=["vue", "vuejs"]),
    skill("Tailwind CSS", "Frontend", deps=["tailwindcss"], usage=r"className=", tags=["tailwindcss"]),
    skill("Animation", "Frontend", js=["framer-motion", "gsap", "three"], usage=r"<motion\.|useScroll|useSpring"),
    # AI and machine learning
    skill("PyTorch", "AI and machine learning", top=1, py=["torch"], needs=r"nn\.\w+|\.backward\(|torch\.optim|DataLoader\(|torch\.(?!cuda|manual_seed|__version__|version|device\b|backends|save|load)\w+", usage=r"nn\.Module|\.backward\(|torch\.", tags=["pytorch"]),
    skill("TensorFlow, Keras", "AI and machine learning", top=1, py=["tensorflow", "keras"], tags=["tensorflow", "keras"]),
    skill("Hugging Face Transformers", "AI and machine learning", top=1, py=["transformers"], usage=r"from_pretrained", tags=["transformers", "huggingface"]),
    skill("Fine-tuning, LoRA", "AI and machine learning", top=1, py=["peft", "trl", "unsloth"], text=r"\b\w*Trainer\(", usage=r"get_peft_model|LoraConfig", tags=["fine-tuning", "lora"]),
    skill("LLM apps", "AI and machine learning", top=1, py=["openai", "anthropic", "google.generativeai", "google.genai", "groq", "langchain", "langchain_core", "langgraph", "litellm", "ollama"], js=["openai", "@anthropic-ai/sdk", "@google/generative-ai", "@google/genai", "langchain", "ai"], tags=["llm", "rag"]),
    skill("AI agents, MCP", "AI and machine learning", top=1, py=["mcp", "fastmcp"], js=["@modelcontextprotocol/sdk"], tags=["mcp", "ai-agents"]),
    skill("Vector search, embeddings", "AI and machine learning", top=1, py=["faiss", "sentence_transformers", "chromadb", "pinecone", "qdrant_client"], usage=r"faiss\.Index|SentenceTransformer\(", tags=["vector-search", "embeddings"]),
    skill("scikit-learn", "AI and machine learning", top=1, py=["sklearn"], usage=r"GroupKFold|cross_val|\.fit\(", tags=["scikit-learn", "machine-learning"]),
    skill("XGBoost, LightGBM", "AI and machine learning", py=["xgboost", "lightgbm", "catboost"]),
    skill("NLP", "AI and machine learning", top=1, py=["gensim", "nltk", "spacy", "transformers", "sentence_transformers"], tags=["nlp"]),
    skill("Computer vision", "AI and machine learning", py=["cv2", "torchvision", "ultralytics"], tags=["computer-vision"]),
    skill("Audio", "AI and machine learning", py=["librosa", "torchaudio", "soundfile"], usage=r"librosa\.", tags=["audio"]),
    skill("Experiment tracking", "AI and machine learning", py=["wandb", "mlflow"], usage=r"wandb\.(init|log)|mlflow\."),
    # Data
    skill("pandas, NumPy", "Data", top=1, py=["pandas", "numpy"], usage=r"\.groupby\(|pd\.|np\.", tags=["pandas", "numpy", "data-science"]),
    skill("Statistics", "Data", top=1, py=["scipy", "statsmodels"], usage=r"ttest|wilcoxon|mannwhitney|stats\.", tags=["statistics"]),
    skill("Charts", "Data", py=["matplotlib", "seaborn", "plotly"], usage=r"plt\.|sns\.|px\."),
    # Practice
    skill("Data structures and algorithms", "Practice", top=1, repo=r"(^|[-_ ])(dsa|leetcode|algorithms?|competitive)([-_ ]|$)", count_files=(r"\.(java|py|cpp|c|js|ts|go)$", "solution", "solutions"), tags=["dsa", "leetcode", "algorithms"]),
    skill("Automated tests", "Practice", top=1, py=["pytest", "unittest"], files=r"\.(test|spec)\.(ts|tsx|js|jsx)$|(^|/)[A-Z]\w*Test\.java$", count=(r"^\s*(?:async )?def test_\w+|^\s*(?:test|it)\(|^\s*@Test\b", "test", "tests"), tags=["testing"]),
    skill("Docker", "Practice", top=1, files=r"(^|/)(Dockerfile|docker-compose\.ya?ml|compose\.ya?ml)$", tags=["docker"]),
    skill("GitHub Actions", "Practice", files=r"^\.github/workflows/.+\.ya?ml$", tags=["github-actions", "ci"]),
]
