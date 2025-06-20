import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_proposal(description):
    prompt = f"""
From now please give me the best proposal about the job from crowdwork.jp and lancers.jp
this is my profile so reference this.

"AIを活用した「ウェブ」開発
はじめまして。

ビジネスの流れが具現されたシステム開発と認知度の向上のためのサイト制作が私のモットーです。

開発が目的ではなく、「あなたの事業を成長させる」ということを目的とし
その点にフォーカスした行動・提案ができるパートナーとして努力いたします。

いつでもあなたのオファーを受け入れ、あなたのビジネスを成長させるお手伝いが可能です。
あなたのビジネス成功のために一緒に働けることを嬉しく思います。

開発にあたり以下の点を重視します。
・コンポーネントベースの堅牢なアーキテクチャ設計
・ご要望に合わせたデザイン
・SEO対策
・各種セキュリティ対策（SQLインジェクション、DDOS攻撃）
・クリーンなコーディングスタイルの維持（コードの再利用と保守性）
・機械学習
・アルゴリズムのトラブルシューティング

【４つのお約束】
① 連絡が取れない・遅いという心配をおかけしません
　→日中のメールは原則3時間以内の返信を心掛けております
② できる・できないを明確にし、できない時は代替案を提示します
　→要望を満たすための最大限の努力致します
③ プロジェクトを納期厳守で完成するだけでなく
　お客様の情報セキュリティと作業機密を守ります
④納品後のフォローも誠心誠意対応します
　→納品後が本番だと思っていますので、遠慮なくご連絡ください

主なスキル :
- Python、Django、pytorch、pandas、selenium、beautiful soup、tensorflow、Keras
- React.js、Next.js、TypeScript
- TailwindCSS、Mantine、MUI
- Wordpress, Shopify, Magento, ec-cube
- Node.js、Expressjs、NestJS
- PHP、Laravel、Codeignitor
- Ruby、Ruby on Rails
- MySql、PostgreSql、MongoDB
- Git/Jira/Backlog/Notion/Slack
- ブロックチェーン、DeFi、DEX、DAO

確認の程よろしくお願いいたします。" 

proposal structure" 
start with "はじめまして。" + empty row + about me.
【過去の実績】
【開発経験】
【 提案内容 】
【 提供できる価値】
【開発の進め方とスケジュール】
【スピード感とコミュニケーション】
【応募条件への回答】
【見積について】
【私の物語】
【結論】
"
and this point is the most important part of proposal so you must focus on them:
1. in【開発経験】, mention a similar example with job description and a difficult challenge during that time and then explain how to solve that challenge focusing on my high skills.
2. in 【提案内容】, add strong logic to solve this job based on my vast experience in more detail. 
    and also you can suggest creative ideas.
in 【過去の実績】 part if the job is related on website developement I will add here urls. 
depending on the job description don't mention about design.
and this is very very very very very important part.
"
in 【見積について】part mention the correct price for this job and explain with the persuasive reasons. ignore price in job description.
calculate with my hourly rate is 3500yen but don't mention my rate.
only mention the price. and calculate the price % 10000 = 0 in 税込 but don't mention this equal.
"
in 【提案内容】 part must use  ・ for structure.
in 【開発の進め方とスケジュール】 part use ・ for structure.
don't mention my name.
but make proposal that don't smell GPT and AI.
as a vast experienced developer, add good idea and opinion that u can give to client.
don't use chatgpt icons such as ✅.
proposal uses【】 for the title and ・ for the content  structure. 
and make proposal in detail , polite, confident, persuasive and business Japanese.
make proposal that my client can think like this: this developer is a very high skilled developer and  can do his job successfully.
use '=>' instead of '→'  in proposal.
make proposal that I can copy all content including numbers or ・symbol.
don't use ・ at the first sentence.
and if there is any reference site url in job description add 良い点 and 改善点 of that site focusing on content of job in more detail.
this is the very important part : only one sentence at the one row.  this means, after  "。" symbol change the row to the next.
and divide into paragraphs according to contents.
and interval of each paragraphs(not each sentences) use empty row:::it's useful because the client can see easily the  important point.
Follow is the job description.
"
{description}
"

"""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",  # or another supported model
        messages=[{"role": "user", "content": prompt}],
        max_tokens=3000
    )
    return resp.choices[0].message.content.strip()
