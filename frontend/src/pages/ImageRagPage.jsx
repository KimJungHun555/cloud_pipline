import {
    useEffect,
    useState,
} from "react";

import styled from "styled-components";

import ImageUploader
    from "../components/ImageUploader";

import AnalysisResult
    from "../components/AnalysisResult";

import ImageResultGrid
    from "../components/ImageResultGrid";

import {
    useImageRagMutation
} from "../query/useImageRagQuery";


const ImageRagPage = () => {

    const [selectedFile, setSelectedFile] =
        useState(null);

    const [previewUrl, setPreviewUrl] =
        useState(null);

    const [topK, setTopK] =
        useState(5);


    const imageRagMutation =
        useImageRagMutation();


    // ---------------------------------------
    // 파일 선택
    // ---------------------------------------

    const handleFileChange = (event) => {

        const file =
            event.target.files?.[0];

        if (!file) {
            return;
        }

        setSelectedFile(file);

        const url =
            URL.createObjectURL(file);

        setPreviewUrl(url);

        imageRagMutation.reset();
    };


    // ---------------------------------------
    // Object URL 정리
    // ---------------------------------------

    useEffect(() => {

        return () => {

            if (previewUrl) {
                URL.revokeObjectURL(
                    previewUrl
                );
            }

        };

    }, [previewUrl]);


    // ---------------------------------------
    // 검색 실행
    // ---------------------------------------

    const handleSearch = () => {

        if (!selectedFile) {
            alert(
                "이미지를 먼저 선택해주세요."
            );

            return;
        }


        imageRagMutation.mutate({

            file: selectedFile,

            topK: topK,

        });
    };


    return (
        <Page>

            <Header>

                <Title>
                    Korean Food Image RAG
                </Title>

                <SubTitle>
                    음식 이미지를 업로드하면
                    AI가 음식을 분석하고 관련 이미지를 검색합니다.
                </SubTitle>

            </Header>


            <MainGrid>

                <ImageUploader
                    selectedFile={selectedFile}
                    previewUrl={previewUrl}
                    onFileChange={handleFileChange}
                />


                <ControlSection>

                    <ControlTitle>
                        이미지 검색
                    </ControlTitle>

                    <Label>
                        검색 이미지 개수
                    </Label>

                    <Select
                        value={topK}
                        onChange={(event) =>
                            setTopK(
                                Number(event.target.value)
                            )
                        }
                    >

                        <option value={3}>
                            3개
                        </option>

                        <option value={5}>
                            5개
                        </option>

                        <option value={10}>
                            10개
                        </option>

                        <option value={20}>
                            20개
                        </option>

                    </Select>


                    <SearchButton
                        onClick={handleSearch}
                        disabled={
                            !selectedFile ||
                            imageRagMutation.isPending
                        }
                    >

                        {imageRagMutation.isPending
                            ? "AI 분석 중..."
                            : "이미지 분석"}

                    </SearchButton>


                    {imageRagMutation.isError && (

                        <ErrorMessage>

                            {imageRagMutation.error
                                    ?.response
                                    ?.data
                                    ?.detail
                                ??
                                "이미지 분석에 실패했습니다."}

                        </ErrorMessage>

                    )}

                </ControlSection>

            </MainGrid>


            {imageRagMutation.data && (

                <ResultSection>

                    <AnalysisResult
                        data={
                            imageRagMutation.data
                        }
                    />

                    <ImageResultGrid
                        images={
                            imageRagMutation
                                .data
                                .results
                        }
                    />

                </ResultSection>

            )}

        </Page>
    );
};


export default ImageRagPage;

const Page = styled.div`
    min-height: 100vh;
    padding: 50px;

    background: #0f1117;
    color: #f5f7fa;
`;

const Header = styled.header`
    max-width: 1200px;
    margin: 0 auto 30px;
`;

const Title = styled.h1`
    margin: 0;

    font-size: 36px;
    font-weight: 700;

    color: #f8fafc;
`;

const SubTitle = styled.p`
    margin-top: 10px;

    color: #8b93a1;
    font-size: 16px;
`;

const MainGrid = styled.div`
    max-width: 1200px;
    margin: 0 auto;

    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 24px;

    @media (max-width: 900px) {
        grid-template-columns: 1fr;
    }
`;

const ControlSection = styled.section`
    height: fit-content;
    padding: 24px;

    background: #181b24;

    border: 1px solid #2a2f3a;
    border-radius: 16px;
`;

const ControlTitle = styled.h2`
    margin: 0 0 24px;

    color: #f5f7fa;
`;

const Label = styled.label`
    display: block;
    margin-bottom: 8px;

    font-size: 14px;
    font-weight: 600;

    color: #cbd5e1;
`;

const Select = styled.select`
    width: 100%;
    padding: 12px;

    color: #f5f7fa;

    background: #20242f;

    border: 1px solid #343a46;
    border-radius: 8px;

    font-size: 15px;

    outline: none;

    &:focus {
        border-color: #6366f1;
    }
`;

const SearchButton = styled.button`
    width: 100%;

    margin-top: 20px;
    padding: 14px;

    border: none;
    border-radius: 9px;

    background: #6366f1;
    color: white;

    font-size: 16px;
    font-weight: 600;

    cursor: pointer;

    transition: 0.2s;

    &:hover:not(:disabled) {
        background: #4f46e5;
    }

    &:disabled {
        opacity: 0.4;
        cursor: not-allowed;
    }
`;

const ErrorMessage = styled.div`
    margin-top: 15px;
    padding: 12px;

    background: #35191c;
    color: #fca5a5;

    border: 1px solid #7f1d1d;
    border-radius: 8px;

    font-size: 14px;
`;

const ResultSection = styled.div`
    max-width: 1200px;
    margin: 24px auto 0;

    display: flex;
    flex-direction: column;

    gap: 24px;
`;