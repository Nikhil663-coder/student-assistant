"""
generate_data.py
Generates faq.csv (40 rows) and feedback.csv (200 rows) in the same directory as this script.
Run with: python data/generate_data.py
"""

import os
import csv

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# FAQ DATA  (40 questions covering all required topics)
# ---------------------------------------------------------------------------

FAQ_ROWS = [
    # Exam schedule (5)
    ("When will the exam schedule be released?",
     "The exam schedule is typically released 3 weeks before the examination period on the university portal and notice boards."),
    ("How do I check my exam timetable online?",
     "Log in to the student portal and navigate to Examinations > My Timetable to view your personalised exam schedule."),
    ("What should I do if two of my exams are scheduled at the same time?",
     "Report the clash immediately to the Examination Controller's office with your registration number. A rescheduled slot will be arranged within 48 hours."),
    ("How can I apply for a re-evaluation of my exam paper?",
     "Submit a re-evaluation application form at the Examination section along with the prescribed fee within 15 days of the result declaration."),
    ("Is there a grace period for submitting exam fees?",
     "Exam fees must be paid by the announced deadline. A late fee of ₹500 is applicable within 3 days after the deadline; after that the student may be barred from exams."),
    # Fee payment (5)
    ("How do I pay my semester tuition fee?",
     "Tuition fees can be paid online via the student portal using net banking, UPI, or credit/debit card, or in person at the accounts office."),
    ("What is the last date to pay the semester fee without penalty?",
     "The last date is specified in the academic calendar. Fees paid after the due date attract a fine of ₹200 per day up to a maximum of 10 days."),
    ("What happens if I cannot pay the fees on time due to financial difficulty?",
     "Students facing financial hardship should contact the Scholarship and Financial Aid office. Emergency fee deferral of up to 30 days can be granted with documentation."),
    ("Is a fee receipt issued after online payment?",
     "Yes. A digital receipt is generated immediately after a successful online payment and is accessible under Payments > History in the student portal."),
    ("How do I get a fee payment certificate?",
     "You can download a fee payment certificate from the student portal under Documents > Fee Certificate or request a physical copy at the accounts office."),
    # Attendance (4)
    ("What is the minimum attendance required to appear for exams?",
     "A minimum of 75% attendance is mandatory in each subject to be eligible to sit for semester examinations."),
    ("How is my attendance recorded?",
     "Attendance is marked by the subject faculty at the start of each lecture using the university's biometric or digital system and updated on the portal daily."),
    ("Can I get a leave of absence and still maintain attendance?",
     "Medical leave supported by a registered medical certificate may be counted as exempted leave by the Dean's office, subject to a maximum of 10% exemption."),
    ("Where can I view my attendance percentage?",
     "Your subject-wise attendance is visible in real time on the student portal under Academics > Attendance Report."),
    # Library (4)
    ("What are the library working hours?",
     "The central library is open Monday to Saturday from 8:00 AM to 10:00 PM and on Sundays from 10:00 AM to 6:00 PM."),
    ("How many books can I borrow at one time?",
     "Undergraduate students may borrow up to 4 books and postgraduate students up to 6 books at a time."),
    ("How do I access e-journals and digital resources?",
     "Digital resources are accessible through the library portal using your student credentials. Off-campus access is available via the VPN provided by IT services."),
    ("What is the fine for returning a library book late?",
     "A late fine of ₹5 per book per day is charged. Accounts with outstanding fines exceeding ₹100 will have borrowing privileges suspended."),
    # Hostel (5)
    ("How do I apply for hostel accommodation?",
     "Submit the hostel application form available on the student portal during the allotment window (usually May–June). Allotment is based on merit and distance from hometown."),
    ("What items are allowed in the hostel?",
     "Personal electronics (laptop, mobile), bedding, and clothing are allowed. High-wattage appliances such as electric kettles and irons are prohibited."),
    ("What are the hostel curfew timings?",
     "Residents must return to the hostel by 10:00 PM on weekdays and 11:00 PM on weekends. Prior permission is required for late-night or overnight absences."),
    ("How do I report a maintenance issue in the hostel?",
     "Log a complaint through the hostel management portal or submit a written request to the warden's office. Issues are typically resolved within 48 hours."),
    ("Is Wi-Fi available in the hostel?",
     "Yes. High-speed Wi-Fi is available across all hostel blocks between 6:00 AM and 12:00 midnight. Each student gets 50 GB of data per month."),
    # Placements (4)
    ("How do I register for placement activities?",
     "Register on the placement portal using your student ID. Keep your resume and academic records updated."),
    ("What is the minimum CGPA required for placement eligibility?",
     "Most companies require a minimum CGPA of 6.0 on a 10-point scale. Some premium recruiters require 7.0 or above."),
    ("When does the placement season begin?",
     "The campus placement season typically begins in September for final-year students. Pre-placement talks start in August."),
    ("Can students with backlogs participate in placements?",
     "Students with active backlogs are generally not eligible until all papers are cleared."),
    # Bonafide certificate (4)
    ("How do I apply for a bonafide certificate?",
     "Apply through the student portal under Documents > Bonafide Certificate. Specify the purpose. Processing takes 2 working days."),
    ("For what purposes is a bonafide certificate issued?",
     "A bonafide certificate is issued for educational loans, passport/visa applications, scholarships, government ID applications, and internship verifications."),
    ("Can I get an urgent bonafide certificate?",
     "Yes. Urgent same-day processing is available at the registrar's office upon payment of ₹100 and a written justification."),
    ("Is a bonafide certificate the same as a student ID card?",
     "No. A bonafide certificate is a letter confirming your student status, while a student ID card is a physical identification card."),
    # Scholarships (3)
    ("What scholarships are available for students?",
     "The university offers merit scholarships, sports scholarships, need-based financial aid, and SC/ST/OBC government scholarships."),
    ("How do I apply for a government scholarship?",
     "Government scholarship applications must be submitted on the respective government portal. The university scholarship office helps with income certificates and verification."),
    ("When is the scholarship application window open?",
     "Merit scholarship applications open in July after results are published. Government scholarship deadlines vary; check the scholarship portal for exact dates."),
    # ID card (3)
    ("How do I get a replacement student ID card?",
     "Report the loss to the security office and submit an FIR copy or self-declaration form along with ₹200 at the accounts office. A new card is issued within 3 days."),
    ("What information is printed on the student ID card?",
     "The ID card contains your name, photo, student ID number, department, year of study, blood group, and an emergency contact number."),
    ("Is the student ID card required inside campus?",
     "Yes. All students must carry their ID card on campus at all times. It is required for library access, lab entry, and exam hall entry."),
    # Timetable (3)
    ("Where can I find the class timetable?",
     "The department-wise class timetable is published on the student portal under Academics > Timetable at the beginning of each semester."),
    ("What should I do if there is an error in the published timetable?",
     "Notify your class representative or contact the department office immediately. Corrections are made within 24 hours and the updated timetable is re-published."),
    ("How often is the timetable updated during the semester?",
     "The timetable is set at the start of each semester. Mid-semester changes are made only for unavoidable reasons and are notified at least 48 hours in advance."),
]

# ---------------------------------------------------------------------------
# FEEDBACK DATA  (200 rows, sentiment consistent with rating)
# ---------------------------------------------------------------------------

NEGATIVE_FEEDBACK = [
    ("The registration process was completely broken, took me 3 days to enrol in my courses.", 1),
    ("Staff at the admin office were rude and unhelpful when I asked about fee payment.", 1),
    ("The hostel rooms are dirty and the maintenance team never responds to complaints.", 1),
    ("I missed an exam because the timetable on the portal was wrong. Completely unacceptable.", 1),
    ("Library computers are outdated and half of them don't work. Very disappointing.", 1),
    ("The placement cell gave us no guidance for resume writing. Felt totally abandoned.", 1),
    ("Internet in the hostel disconnects every hour. Impossible to study online.", 1),
    ("My bonafide certificate had the wrong name on it three times in a row.", 1),
    ("The canteen food quality is terrible and the prices keep going up.", 1),
    ("Financial aid office ignored my emails for over a month. Extremely frustrating.", 1),
    ("The admin website is confusing and finding forms takes too long.", 1),
    ("My hostel application was lost and I had to resubmit with no apology.", 1),
    ("The exam hall was overcrowded and poorly ventilated. Very uncomfortable.", 1),
    ("The library book I borrowed had pages missing. No replacement was offered.", 1),
    ("Scholarship disbursement was delayed by 3 months with no communication.", 1),
    ("My attendance was marked absent for a class I attended. Took weeks to fix.", 1),
    ("The placement cell only focuses on IT roles. Other streams get no support.", 1),
    ("The ID card photo booth was out of service for two weeks at semester start.", 1),
    ("Fee portal rejected my payment 4 times before finally processing it.", 1),
    ("The bonafide certificate had the wrong academic year despite being corrected twice.", 1),
    ("The Wi-Fi network goes down almost every evening in the hostel.", 1),
    ("Library scanner is broken and staff say it has been broken for months.", 1),
    ("The exam re-evaluation took 3 months and the marks still weren't updated.", 1),
    ("Hostel security is lax. There have been multiple incidents this semester.", 1),
    ("The class timetable had the same room booked for two different classes.", 1),
    ("Exam schedule changed at the last minute without any official notification.", 2),
    ("The scholarship portal was down during the application deadline week.", 2),
    ("Attendance records are frequently wrong and fixing them is a nightmare.", 2),
    ("The library closes too early on weekends, leaving students with no study space.", 2),
    ("Hostel warden is unapproachable and hostel rules are enforced inconsistently.", 2),
    ("Class timetable conflicts were never properly resolved by the department.", 2),
    ("The student portal is very slow and crashes during peak hours.", 2),
    ("ID card replacement process is unnecessarily complicated and expensive.", 2),
    ("Mock interviews organised by placement cell were poorly structured.", 2),
    ("Fee receipts sometimes don't get generated after online payment.", 2),
    ("The Wi-Fi in classrooms is very weak. Streaming lectures is nearly impossible.", 2),
    ("The exam re-evaluation process takes too long and lacks transparency.", 2),
    ("Hostel mess food is repetitive and nutrition is not considered at all.", 2),
    ("The bonafide certificate takes more than a week despite the stated 2-day turnaround.", 2),
    ("Library book renewal online system frequently shows errors.", 2),
    ("I had to visit the accounts office five times to resolve a fee discrepancy.", 2),
    ("The placement portal UX is confusing and job listings are often outdated.", 2),
    ("Attendance exemption for medical leave is very hard to get approved.", 2),
    ("Student grievance portal is non-functional most of the time.", 2),
    ("The department office never responds to timetable error reports in time.", 2),
    ("The portal crashed twice during exam registration. Very stressful.", 2),
    ("My fee payment went through but no receipt was generated. Took a week to fix.", 2),
    ("The hostel maintenance ignored my complaint for two weeks.", 2),
    ("Placement portal has broken links for half the job descriptions.", 2),
    ("Library fine was charged even though I returned the book on time.", 2),
    ("ID card photo was printed upside down. Had to come back multiple times.", 2),
    ("Scholarship rejection notice came with no reason given.", 2),
    ("Exam dates clash for two of my electives. Still unresolved after two weeks.", 2),
    ("The Wi-Fi password changes without notice and IT support is unresponsive.", 2),
    ("The bonafide certificate had my department listed incorrectly.", 2),
]

NEUTRAL_FEEDBACK = [
    ("The administration is average. Some processes work well, others need improvement.", 3),
    ("Library resources are okay but the digital catalogue could be better organised.", 3),
    ("The hostel facilities are basic. Nothing exceptional but nothing terrible either.", 3),
    ("Placement preparation workshops are decent, though more mock tests would help.", 3),
    ("Fee payment online is straightforward, but the portal interface feels dated.", 3),
    ("The exam schedule was released on time this semester. Hope it stays consistent.", 3),
    ("Bonafide certificates are issued correctly but the process could be faster.", 3),
    ("The scholarship information is available but could be communicated more proactively.", 3),
    ("Student ID card quality is acceptable. Would prefer a more durable material.", 3),
    ("Class timetable is published on time but sometimes subject-wise clash resolution is slow.", 3),
    ("The library has a decent collection. Would appreciate more recent editions of textbooks.", 3),
    ("Hostel internet is functional during daytime but slows significantly at night.", 3),
    ("The attendance portal is usually accurate. Had one issue that was quickly resolved.", 3),
    ("Placement cell sends regular updates which is appreciated, though response time varies.", 3),
    ("The administration manages large volumes of students reasonably well.", 3),
    ("The exam re-evaluation fee is a bit high, but the process itself is fairly clear.", 3),
    ("The canteen is average. Breakfast options are good; dinner needs improvement.", 3),
    ("Online fee payment works most of the time. Occasional gateway errors are annoying.", 3),
    ("The student portal has useful features but the mobile experience is poor.", 3),
    ("Department faculty are generally helpful, but availability during office hours varies.", 3),
    ("The library study rooms could be better maintained. Currently they are just adequate.", 3),
    ("Hostel maintenance takes about 2–3 days on average, which is acceptable.", 3),
    ("The scholarship portal works, though it could have clearer eligibility criteria listed.", 3),
    ("Class attendance is marked regularly. A few missed entries were corrected promptly.", 3),
    ("Registration was smooth this semester. Last semester it was a mess, so improvement noted.", 3),
    ("The placement team is doing an okay job. More diverse companies would be welcome.", 3),
    ("Fee payment deadlines are communicated but slightly late sometimes.", 3),
    ("The ID card replacement took 4 days instead of the promised 3. Minor inconvenience.", 3),
    ("Library e-resources are accessible and the VPN setup instructions are clear enough.", 3),
    ("The exam timetable app needs a redesign but the information itself is accurate.", 3),
    ("The administration has improved over the past year. Still room to grow.", 3),
    ("The administration could improve communication but overall things are manageable.", 3),
    ("The hostel food variety is limited but freshly cooked. It balances out.", 3),
    ("Placement statistics could be shared more transparently with students.", 3),
    ("The library has good resources but could do with longer weekend hours.", 3),
    ("Exam results are published on time, though the portal UI for checking them is clunky.", 3),
    ("ID card renewal was straightforward, though I had to visit the office in person.", 3),
    ("The scholarship portal has improved from last year but still has minor bugs.", 3),
    ("Fee payment is easy. The penalty structure could be explained more clearly upfront.", 3),
    ("Class timetable is published at the start of semester. A few adjustments were made later.", 3),
    ("The attendance policy is strict but fair. I appreciate the consistency.", 3),
    ("The hostel common room is a great space. Would love better seating arrangements.", 3),
    ("Campus internet is decent. Speed varies depending on time of day.", 3),
    ("The student mentorship program is new but shows promise.", 3),
    ("Library printing services are available but can get crowded near deadlines.", 3),
    ("The exam schedule mobile notification feature was added this year. Good improvement.", 3),
    ("The placement cell is active on LinkedIn which is a good sign for student outreach.", 3),
    ("The financial aid office staff are helpful when you meet them in person.", 3),
    ("Bonafide certificates are correct and professional looking. The process just takes time.", 3),
    ("Registration took a few tries but eventually worked without visiting the office.", 3),
    ("The university campus is well maintained. Administrative efficiency is improving too.", 3),
    ("The student portal is mediocre but functional. Gets the basic job done.", 3),
    ("Hostel room allocation process is fair but communication timing could be better.", 3),
    ("Fee portal has improved from previous years. Still could use a mobile app.", 3),
    ("The library has extended hours this semester which is a positive step.", 3),
    ("The placement cell sends too many emails but the content is useful.", 3),
    ("The scholarship criteria are clear but the process feels bureaucratic.", 3),
    ("Bonafide certificates take 2 days as stated. Acceptable but not outstanding.", 3),
    ("Class timetable is published on time but changes are not always communicated well.", 3),
    ("The ID card has basic information. A QR code feature would be a nice addition.", 3),
    ("Attendance tracking is generally accurate. Had one correction request last year.", 3),
    ("The library's new book acquisition process is good but slow.", 3),
    ("Hostel food has improved compared to last semester. Still can be better.", 3),
    ("The exam schedule is communicated via the portal. SMS alerts would be a plus.", 3),
    ("The administration is average on most fronts. Improving steadily though.", 3),
    ("Campus facilities are decent. Regular maintenance would make a big difference.", 3),
]

POSITIVE_FEEDBACK = [
    ("The student portal response time improved significantly after the server upgrade.", 4),
    ("Library staff are very helpful and always willing to assist in finding resources.", 4),
    ("The placement cell organised an excellent aptitude training workshop this month.", 4),
    ("I received my bonafide certificate within 2 days exactly as promised. Very efficient.", 4),
    ("The scholarship application process was well guided by the financial aid office.", 4),
    ("Hostel rooms in Block C were recently renovated and are now very comfortable.", 4),
    ("Online fee payment is seamless and the instant receipt feature is very convenient.", 4),
    ("The class timetable this semester is well planned with no major conflicts.", 4),
    ("Attendance portal is accurate and I can check my records anytime from my phone.", 4),
    ("The library's 24-hour reading room during exams is a great initiative.", 4),
    ("The placement team secured offers from several reputed companies this season.", 4),
    ("Fee payment reminders via SMS and email are very helpful. Never missed a deadline.", 4),
    ("The exam schedule was released early this semester, giving us plenty of prep time.", 4),
    ("The hostel Wi-Fi upgrade has made a huge difference. Streaming lectures is smooth now.", 4),
    ("The ID card was issued within 2 days. The new card design looks professional.", 4),
    ("The scholarship portal is well organised and eligibility criteria are clearly stated.", 4),
    ("The department faculty quickly resolved my timetable conflict. Very professional.", 4),
    ("Library's online renewal system works perfectly. Very convenient for busy students.", 4),
    ("The bonafide certificate had all the correct details and was neatly formatted.", 4),
    ("The placement mock interviews helped me gain real confidence. Excellent program.", 4),
    ("Hostel warden is approachable and resolves maintenance issues within 24 hours.", 4),
    ("The registration process this semester was completely hassle-free.", 4),
    ("Fee receipts are always generated instantly after payment. Very reliable.", 4),
    ("The library has acquired many new titles this semester. Great to see investment.", 4),
    ("The attendance exemption for medical leave was processed smoothly by the dean's office.", 4),
    ("Campus placement statistics improved compared to last year. The team is doing well.", 4),
    ("The scholarship amount was credited on time. Great support from the university.", 4),
    ("The student grievance portal is now functional and responses are timely.", 4),
    ("The department office handles timetable queries efficiently now.", 4),
    ("Online resources through the library portal are excellent. Very easy to access journals.", 4),
    ("I love how the library organises study groups during exam season. Very helpful.", 4),
    ("The placement cell connected me with an excellent internship opportunity.", 4),
    ("Fee payment reminders helped me never miss a deadline. Appreciate the system.", 4),
    ("My scholarship application was processed faster than expected. Very happy.", 4),
    ("The hostel gym was recently upgraded. Great addition for student well-being.", 4),
    ("The exam schedule was shared 4 weeks in advance. Plenty of time to prepare.", 4),
    ("The bonafide certificate service is now fully online. Very convenient.", 4),
    ("Attendance portal sends push notifications if I fall below 75%. Very useful feature.", 4),
    ("The timetable was designed with no back-to-back lectures. Very thoughtful.", 4),
    ("Library staff helped me source a rare textbook through interlibrary loan.", 4),
    ("The placement team organised a career fair with 50+ companies. Great exposure.", 4),
    ("The hostel broadband is reliable and sufficient for group video calls.", 4),
    ("Fee receipts are archived on the portal for years. Very useful for record keeping.", 4),
    ("The scholarship orientation was clear and all documents were explained in detail.", 4),
    ("Library's silent study zone is strictly maintained. Perfect for focused study.", 4),
    ("The registration process was error-free and completed in under 10 minutes.", 4),
    ("ID card was issued on the first day of orientation. Great efficiency.", 4),
    ("The exam re-evaluation request was acknowledged within 24 hours.", 4),
    ("Hostel rooms have been allocated fairly based on merit. Happy with the process.", 4),
    ("Department faculty communicated timetable changes via the portal promptly.", 4),
    ("The placement team is knowledgeable and helpful when you approach them.", 4),
    ("Library subscription to international journals has improved research quality.", 4),
    ("The scholarship portal is now user friendly. Applied in under 10 minutes.", 4),
    ("Hostel maintenance team responded within hours for my plumbing issue.", 4),
    ("The exam schedule was designed with student feedback in mind this year.", 4),
    ("The bonafide certificate QR code for verification is a great security feature.", 4),
    ("Fee payment history is well archived. Useful for income tax and loan purposes.", 4),
    ("Class timetable avoids back-to-back theory subjects. Very student-friendly.", 4),
    ("The placement career fair was well organised with dedicated company booths.", 4),
    ("Library reading room is quiet, clean, and well-lit. Perfect study environment.", 4),
    ("The administration now responds to emails within 1 business day. Huge improvement.", 4),
    ("Hostel Wi-Fi is now reliable and fast. Happy with the infrastructure upgrade.", 4),
    ("Student ID smart card integrates with library and canteen. Very convenient.", 4),
    ("Attendance dashboard is detailed and helps track subject-wise percentage clearly.", 4),
    ("The scholarship orientation session was thorough and answered all our questions.", 4),
    ("The university's placement cell is doing a fantastic job this year. Truly impressive.", 5),
    ("Library facilities are world-class. The digital resources alone are worth the subscription.", 5),
    ("I got an amazing campus placement offer thanks to the excellent training provided.", 5),
    ("The scholarship office guided me through every step and I received full financial aid.", 5),
    ("The hostel experience has been genuinely wonderful this year. Everything works perfectly.", 5),
    ("The student portal is one of the best I've used. Everything is just one click away.", 5),
    ("The exam schedule was clear, timely, and well communicated. Zero confusion.", 5),
    ("The bonafide certificate service is outstanding. Got it within hours of applying.", 5),
    ("The class timetable this semester is perfectly balanced. Kudos to the department.", 5),
    ("The fee payment process is smooth and all my receipts are well organised on the portal.", 5),
    ("I love studying at the library. The ambiance, resources, and staff are all excellent.", 5),
    ("The placement pre-training workshops were among the most valuable experiences here.", 5),
    ("Hostel management has improved dramatically. Cleanliness and food quality are top-notch.", 5),
    ("The ID card was issued on day one of semester. Very prompt and professional.", 5),
    ("Getting a government scholarship was seamless with the university's support.", 5),
    ("My attendance records have always been perfectly accurate. Very reliable system.", 5),
    ("The Wi-Fi across campus is excellent. I can work from the library, canteen, or hostel.", 5),
    ("The re-evaluation process was transparent and my grade was corrected fairly.", 5),
    ("The administration team is proactive and always ready to help students.", 5),
    ("This university genuinely cares about student success. I am proud to study here.", 5),
    ("The university's digital-first approach to administration is commendable.", 5),
    ("Library resources, both physical and digital, are truly world class.", 5),
    ("The placement statistics speak for themselves — 90% placement rate this year.", 5),
    ("I am absolutely satisfied with the scholarship support. Life-changing assistance.", 5),
    ("The hostel has become my home away from home. Everything is excellent.", 5),
    ("Fee payment is fast, transparent, and the receipts are professionally formatted.", 5),
    ("The exam schedule was perfect. Adequate gaps between papers for revision.", 5),
    ("Getting a bonafide certificate was the easiest administrative task here.", 5),
    ("Class timetable is superb. Practical and lecture hours are well balanced.", 5),
    ("The library's 24-hour access during finals is an incredible support for students.", 5),
    ("My placement journey was well supported every step of the way by the team.", 5),
    ("The scholarship guidance I received changed my academic trajectory completely.", 5),
    ("Hostel life is comfortable and safe. I feel completely at home.", 5),
    ("The student ID card was beautifully designed and issued before classes even started.", 5),
    ("Attendance system is fair and transparent. All queries resolved professionally.", 5),
    ("The administration has set a benchmark for student-centric services.", 5),
    ("The portal is intuitive, fast, and has everything a student needs in one place.", 5),
    ("The career development programs offered by the placement cell are outstanding.", 5),
    ("The university's commitment to student welfare is visible in every department.", 5),
    ("I could not have asked for a better university experience. Truly exceptional.", 5),
    ("The university's efforts to digitise all services is making student life much easier.", 5),
    ("Library's new digital archive with 10,000+ eBooks is a game changer.", 5),
    ("I landed my dream job through the placement cell. Forever grateful.", 5),
    ("Full scholarship coverage has allowed me to focus entirely on academics.", 5),
    ("The hostel is well-managed, safe, and feels like a real community.", 5),
    ("Online fee payment with instant receipt is exactly how it should work.", 5),
    ("The exam schedule was shared with a 4-week buffer. Perfectly managed.", 5),
    ("My bonafide certificate was ready in 2 hours. Incredibly fast service.", 5),
    ("The class schedule is thoughtfully designed. No scheduling overlaps at all.", 5),
    ("The library staff went above and beyond to help me find my research sources.", 5),
]

SENTIMENT_MAP = {1: "negative", 2: "negative", 3: "neutral", 4: "positive", 5: "positive"}


def write_faq(path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["question", "answer"])
        for q, a in FAQ_ROWS:
            writer.writerow([q, a])
    print(f"[OK] faq.csv written ({len(FAQ_ROWS)} rows) → {path}")


def write_feedback(path):
    rows = []
    # NEGATIVE_FEEDBACK has 55 entries (25 rated 1, 30 rated 2) → take first 55
    for text, rating in NEGATIVE_FEEDBACK[:55]:
        rows.append((text, rating, SENTIMENT_MAP[rating]))
    # NEUTRAL_FEEDBACK → take first 65
    for text, rating in NEUTRAL_FEEDBACK[:65]:
        rows.append((text, rating, SENTIMENT_MAP[rating]))
    # POSITIVE_FEEDBACK → take first 80
    for text, rating in POSITIVE_FEEDBACK[:80]:
        rows.append((text, rating, SENTIMENT_MAP[rating]))

    assert len(rows) == 200, f"Expected 200 rows, got {len(rows)}"

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["feedback", "rating", "sentiment"])
        for feedback, rating, sentiment in rows:
            writer.writerow([feedback, rating, sentiment])
    print(f"[OK] feedback.csv written ({len(rows)} rows) → {path}")


if __name__ == "__main__":
    faq_path = os.path.join(SCRIPT_DIR, "faq.csv")
    feedback_path = os.path.join(SCRIPT_DIR, "feedback.csv")
    write_faq(faq_path)
    write_feedback(feedback_path)
    print("Done. Both CSVs generated successfully.")
