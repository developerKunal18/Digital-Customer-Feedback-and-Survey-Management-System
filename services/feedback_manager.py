import csv
from datetime import datetime
from pathlib import Path

from services.storage import load_data, save_data, next_id


class FeedbackManager:

    def __init__(self):
        self.customers = load_data("customers")
        self.surveys = load_data("surveys")
        self.responses = load_data("responses")

    def save_all(self):
        save_data("customers", self.customers)
        save_data("surveys", self.surveys)
        save_data("responses", self.responses)

    def get_customer(self, customer_id):
        return next(
            (
                customer for customer in self.customers
                if customer["id"] == customer_id
            ),
            None
        )

    def get_survey(self, survey_id):
        return next(
            (
                survey for survey in self.surveys
                if survey["id"] == survey_id
            ),
            None
        )

    def register_customer(self, name, email, phone):
        name = name.strip()
        email = email.strip().lower()
        phone = phone.strip()

        if not name:
            raise ValueError("Customer name is required.")

        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        if any(
            customer["email"].lower() == email
            for customer in self.customers
        ):
            raise ValueError("Email already registered.")

        customer = {
            "id": next_id(self.customers),
            "name": name,
            "email": email,
            "phone": phone,
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.customers.append(customer)
        self.save_all()

        return customer

    def list_customers(self):
        return self.customers

    def create_survey(self, title, description, questions):
        title = title.strip()
        description = description.strip()

        if not title:
            raise ValueError("Survey title is required.")

        if not questions:
            raise ValueError("Add at least one question.")

        prepared_questions = []

        for question in questions:
            text = question["text"].strip()
            question_type = question["type"]

            if not text:
                raise ValueError("Question text cannot be empty.")

            if question_type not in ["rating", "text"]:
                raise ValueError("Invalid question type.")

            prepared_questions.append({
                "id": len(prepared_questions) + 1,
                "text": text,
                "type": question_type
            })

        survey = {
            "id": next_id(self.surveys),
            "title": title,
            "description": description,
            "questions": prepared_questions,
            "active": True,
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.surveys.append(survey)
        self.save_all()

        return survey

    def list_surveys(self, active_only=False):
        if active_only:
            return [
                survey for survey in self.surveys
                if survey["active"]
            ]

        return self.surveys

    def set_survey_status(self, survey_id, active):
        survey = self.get_survey(survey_id)

        if not survey:
            raise ValueError("Survey not found.")

        survey["active"] = active
        self.save_all()

        return survey

    def submit_response(self, customer_id, survey_id, answers):
        customer = self.get_customer(customer_id)
        survey = self.get_survey(survey_id)

        if not customer:
            raise ValueError("Customer not found.")

        if not survey:
            raise ValueError("Survey not found.")

        if not survey["active"]:
            raise ValueError("This survey is inactive.")

        already_submitted = any(
            response["customer_id"] == customer_id
            and response["survey_id"] == survey_id
            for response in self.responses
        )

        if already_submitted:
            raise ValueError(
                "Customer has already submitted this survey."
            )

        questions = survey["questions"]

        if len(answers) != len(questions):
            raise ValueError("Answer count does not match questions.")

        prepared_answers = []

        for question, answer in zip(questions, answers):
            answer = answer.strip()

            if not answer:
                raise ValueError(
                    f"Answer required for: {question['text']}"
                )

            if question["type"] == "rating":
                try:
                    rating = int(answer)
                except ValueError:
                    raise ValueError(
                        "Rating answers must be whole numbers."
                    )

                if not 1 <= rating <= 5:
                    raise ValueError(
                        "Rating must be between 1 and 5."
                    )

                answer = rating

            prepared_answers.append({
                "question_id": question["id"],
                "answer": answer
            })

        response = {
            "id": next_id(self.responses),
            "customer_id": customer_id,
            "survey_id": survey_id,
            "answers": prepared_answers,
            "submitted_at": datetime.now().isoformat(
                timespec="seconds"
            )
        }

        self.responses.append(response)
        self.save_all()

        return response

    def get_survey_responses(self, survey_id):
        if not self.get_survey(survey_id):
            raise ValueError("Survey not found.")

        return [
            response for response in self.responses
            if response["survey_id"] == survey_id
        ]

    def get_customer_responses(self, customer_id):
        if not self.get_customer(customer_id):
            raise ValueError("Customer not found.")

        return [
            response for response in self.responses
            if response["customer_id"] == customer_id
        ]

    def get_survey_report(self, survey_id):
        survey = self.get_survey(survey_id)

        if not survey:
            raise ValueError("Survey not found.")

        responses = self.get_survey_responses(survey_id)

        report = {
            "survey_title": survey["title"],
            "total_responses": len(responses),
            "question_reports": []
        }

        for question in survey["questions"]:
            question_answers = []

            for response in responses:
                for answer in response["answers"]:
                    if answer["question_id"] == question["id"]:
                        question_answers.append(answer["answer"])

            question_report = {
                "question": question["text"],
                "type": question["type"],
                "total_answers": len(question_answers)
            }

            if question["type"] == "rating":
                ratings = question_answers

                average = (
                    sum(ratings) / len(ratings)
                    if ratings else 0
                )

                question_report["average_rating"] = round(
                    average, 2
                )

                question_report["highest_rating"] = (
                    max(ratings) if ratings else None
                )

                question_report["lowest_rating"] = (
                    min(ratings) if ratings else None
                )

            else:
                question_report["text_answers"] = question_answers

            report["question_reports"].append(question_report)

        return report

    def export_survey_report(self, survey_id):
        survey = self.get_survey(survey_id)

        if not survey:
            raise ValueError("Survey not found.")

        responses = self.get_survey_responses(survey_id)

        export_dir = (
            Path(__file__).resolve().parent.parent / "exports"
        )

        export_dir.mkdir(exist_ok=True)

        file_path = export_dir / f"survey_{survey_id}_responses.csv"

        with file_path.open(
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Response ID",
                "Customer Name",
                "Customer Email",
                "Survey",
                "Question",
                "Answer",
                "Submitted At"
            ])

            for response in responses:
                customer = self.get_customer(
                    response["customer_id"]
                )

                if not customer:
                    continue

                for answer in response["answers"]:
                    question = next(
                        (
                            q for q in survey["questions"]
                            if q["id"] == answer["question_id"]
                        ),
                        None
                    )

                    if not question:
                        continue

                    writer.writerow([
                        response["id"],
                        customer["name"],
                        customer["email"],
                        survey["title"],
                        question["text"],
                        answer["answer"],
                        response["submitted_at"]
                    ])

        return file_paths
