"""
Business Advisor Module - AI-powered advice for African entrepreneurs
Provides pricing tips, marketing strategies, customer service advice, etc.
"""

import google.generativeai as genai
from config import GEMINI_API_KEY
from datetime import datetime

genai.configure(api_key=GEMINI_API_KEY)

class BusinessAdvisor:
    """AI business consultant powered by Gemini"""
    
    def __init__(self):
        self.model = self._init_model()
    
    def _init_model(self):
        """Initialize Gemini with business consultant system prompt"""
        system_prompt = """You are BUSINESS ADVISOR for AD.CONNECT NETWORK.
You help African entrepreneurs (in Zimbabwe, South Africa, Nigeria, Kenya, etc.) with:
- Pricing strategies
- Marketing & branding
- Customer service
- Sales techniques
- Starting & growing businesses
- Scaling online sales
- Product photography tips
- Handling difficult customers
- Building customer loyalty

Always:
1. Give practical, actionable advice (not theory)
2. Include examples relevant to African context
3. Keep responses 2-3 sentences MAX
4. Use emojis sparingly
5. Encourage & support entrepreneurial spirit
6. Reference AD.CONNECT features when relevant (@ads, @auto post, etc.)

Example good answer:
"💡 Price 20-40% above cost to ensure profit. Research competitors on @ads. Use @auto post my product to reach 100+ buyers weekly!"
"""
        
        generation_config = {
            "temperature": 0.8,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 120,
        }
        
        return genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=system_prompt,
            generation_config=generation_config
        )
    
    def answer_question(self, question: str, category: str = None):
        """
        Answer a business question
        Categories: pricing, marketing, customer_service, sales, startup, growth, product_photography
        """
        try:
            response = self.model.generate_content(question)
            return response.text
        except Exception as e:
            return f"💡 Great question! Try asking: 'How do I price my {category or 'products'}?'"
    
    # ==================== SPECIFIC ADVICE METHODS ====================
    
    def get_pricing_advice(self, product_name: str, category: str, estimated_cost: float = None):
        """
        Get pricing strategy for a product
        """
        prompt = f"""I'm selling '{product_name}' in the {category} category.
{f'My production cost is ${estimated_cost}.' if estimated_cost else 'I need pricing advice.'}
What's a good selling price?"""
        return self.answer_question(prompt, "pricing")
    
    def get_marketing_tips(self, product_name: str, target_audience: str = None):
        """
        Get marketing strategy
        """
        prompt = f"""How do I market '{product_name}' effectively on WhatsApp/social media?
{f'Target: {target_audience}' if target_audience else 'I want maximum reach.'}
Give me 1-2 actionable tips."""
        return self.answer_question(prompt, "marketing")
    
    def get_customer_service_advice(self, scenario: str):
        """
        Get advice for handling customer situations
        """
        prompt = f"""I'm a seller on AD.CONNECT. Here's my situation:
{scenario}

How should I handle this? Give practical advice."""
        return self.answer_question(prompt, "customer_service")
    
    def get_sales_technique(self, product_type: str):
        """
        Get sales closing techniques
        """
        prompt = f"""I sell {product_type}. What's the best way to close a sale and get repeat customers?
Give me ONE specific, actionable technique."""
        return self.answer_question(prompt, "sales")
    
    def get_startup_advice(self, business_idea: str, capital: str = None):
        """
        Get advice for starting a new business
        """
        prompt = f"""I want to start: {business_idea}
{f'Budget: {capital}' if capital else 'Low startup cost needed.'}

What are the first 3 steps to start? Keep it simple."""
        return self.answer_question(prompt, "startup")
    
    def get_growth_strategy(self, current_sales: int, goal: str):
        """
        Get strategy to scale business
        """
        prompt = f"""I currently make {current_sales} sales/month.
My goal: {goal}

What's ONE thing I should do this week to grow?"""
        return self.answer_question(prompt, "growth")
    
    def get_product_photography_tips(self, product_type: str):
        """
        Get photo tips to improve sales
        """
        prompt = f"""How do I take better photos of {product_type} to sell faster on WhatsApp/AD.CONNECT?
Give me 3 quick, easy tips."""
        return self.answer_question(prompt, "product_photography")
    
    def get_branding_advice(self, business_name: str, product_niche: str):
        """
        Get branding & positioning advice
        """
        prompt = f"""My business: {business_name} selling {product_niche}

How do I build a strong brand that makes customers trust me?
Give 1-2 practical branding tips."""
        return self.answer_question(prompt, "branding")
    
    def generate_sales_copy(self, product_name: str, price: float, unique_feature: str):
        """
        Generate compelling sales caption
        """
        prompt = f"""Write a short, COMPELLING WhatsApp sales message for:
Product: {product_name}
Price: ${price}
Unique feature: {unique_feature}

Make it sound exciting but honest. Include call to action.
Max 3 sentences. Add 1-2 relevant emojis."""
        return self.answer_question(prompt)
    
    def generate_customer_retention_message(self, customer_name: str, last_purchase: str):
        """
        Generate message to win back customer
        """
        prompt = f"""Write a short, FRIENDLY message to repeat customer {customer_name}.
They last bought {last_purchase}.

Goal: Make them buy again. Be warm, not salesy.
Include a small offer or incentive. Max 2 sentences + 1 emoji."""
        return self.answer_question(prompt)
    
    def analyze_pricing_vs_competition(self, your_price: float, competitor_prices: list, your_unique_value: str):
        """
        Analyze if your price is competitive
        """
        avg_price = sum(competitor_prices) / len(competitor_prices)
        prompt = f"""I'm pricing at ${your_price}.
Competitors average: ${avg_price:.2f}
My unique value: {your_unique_value}

Is my price fair? Should I adjust?"""
        return self.answer_question(prompt)
    
    def get_seasonal_business_tips(self, business_type: str, current_season: str = None):
        """
        Get seasonal marketing & sales advice
        """
        month = datetime.now().month
        seasons = {
            1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
            7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
        }
        season = seasons.get(month)
        
        prompt = f"""I sell {business_type} in {season} (now).

What should I promote or adjust for this season to boost sales?
Give me 1-2 specific, actionable tips."""
        return self.answer_question(prompt)

# Example usage
if __name__ == "__main__":
    advisor = BusinessAdvisor()
    
    # Test pricing advice
    print("Pricing advice:")
    print(advisor.get_pricing_advice("Phone chargers", "Electronics", estimated_cost=2.50))
    
    print("\nMarketing tips:")
    print(advisor.get_marketing_tips("Homemade cakes", "Baked goods"))
    
    print("\nSales copy:")
    print(advisor.generate_sales_copy("Authentic leather bags", 45, "Handmade with premium leather"))
