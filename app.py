import streamlit as st
from rag_engine import get_rag_chain

st.set_page_config(page_title="Sales Analytics RAG Engine", page_icon="🛒", layout="wide")

st.title("🛒 E-Commerce Sales Analytics RAG Engine")
st.caption("Powered by LangChain, MongoDB Atlas Vector Search, and Groq LLM")

# Initialize RAG chain into Streamlit session state
@st.cache_resource
def load_chain():
    rag_chain, retriever = get_rag_chain()
    return rag_chain, retriever

rag_chain, retriever = load_chain()

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask about sales trends, reviews, or product feedback..."):
    # Display user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Searching sales vector index..."):
            response = rag_chain.invoke(prompt)
            st.markdown(response)

            # Expandable section showing retrieved source contexts
            docs = retriever.invoke(prompt)
            with st.expander("🔍 View Retrieved MongoDB Documents"):
                for doc in docs:
                    st.write(f"**Category:** {doc.metadata.get('category')} | **Region:** {doc.metadata.get('region')}")
                    st.write(f"_{doc.page_content}_")
                    st.divider()

    st.session_state.messages.append({"role": "assistant", "content": response})